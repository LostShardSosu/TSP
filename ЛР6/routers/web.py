from pathlib import Path

import httpx
from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates

from auth import ACCESS_TOKEN_EXPIRE_MINUTES
from models import RoleType, StatusOrder

router = APIRouter(include_in_schema=False, default_response_class=HTMLResponse)
templates = Jinja2Templates(directory=Path(__file__).resolve().parents[1] / "templates")
statuses = {StatusOrder.CREATE: "Создан", StatusOrder.PROCESS: "В работе",
            StatusOrder.COMPLETE: "Выполнен"}


def money(value):
    return f"{value:,.2f}".replace(",", " ").replace(".", ",") + " ₽"


templates.env.filters["money"] = money


def page(request, template, status=200, **data):
    user = getattr(request.state, "user", None)
    return templates.TemplateResponse(
        request=request, name=template, status_code=status,
        context=dict(user=user, admin=bool(user and user["role"] == RoleType.ADMIN),
                     statuses=statuses, **data)
    )


def redirect(path):
    return RedirectResponse(path, status_code=303)


async def api(request: Request):
    # Запрос проходит через маршруты и зависимости REST API в том же процессе.
    transport = httpx.ASGITransport(app=request.app, raise_app_exceptions=False)
    async with httpx.AsyncClient(transport=transport, base_url="http://shop/api/") as client:
        token = request.cookies.get("shop_token")
        if token and token.isascii() and token.isprintable():
            client.headers["Authorization"] = f"Bearer {token}"
            response = await client.get("users/me")
            if response.status_code != 401:
                request.state.user = response.raise_for_status().json()
        yield client


async def api_error(request, exc):
    response = exc.response
    if response.status_code == 401 and response.request.url.path != "/api/login":
        result = redirect("/login")
        result.delete_cookie("shop_token")
        return result
    messages = {
        "Product not found": "Товар не найден.",
        "Order not found": "Заказ не найден.",
        "Overall limit product": "С учётом корзины выбранное количество превышает остаток.",
        "User already exist with this login": "Этот логин уже занят.",
        "Your Cart is Empty": "Корзина пуста.",
        "Product not on the storage in this Amount": "На складе недостаточно товара.",
    }
    detail = "Сервис недоступен. Проверьте историю заказов перед повторным оформлением."
    if response.status_code < 500:
        detail = response.json().get("detail")
        if isinstance(detail, list):
            detail = "Проверьте заполнение полей и допустимые значения."
        detail = messages.get(detail, detail)
    return page(request, "error.html", response.status_code, error=detail)


@router.get("/login")
@router.get("/register")
async def account(request: Request):
    return page(request, "account.html", register=request.url.path == "/register")


@router.post("/register")
@router.post("/login")
async def sign_in(request: Request, client=Depends(api)):
    form = await request.form()
    login, password = form.get("login", "").strip(), form.get("password", "")
    if request.url.path == "/register":
        (await client.post("register", json={"login": login, "password": password})).raise_for_status()
    response = await client.post("login", data={"username": login, "password": password})
    token = response.raise_for_status().json()["access_token"]
    result = redirect("/")
    result.set_cookie("shop_token", token, httponly=True, samesite="strict",
                      secure=request.url.scheme == "https", max_age=ACCESS_TOKEN_EXPIRE_MINUTES * 60)
    return result


@router.post("/logout")
async def logout():
    result = redirect("/")
    result.delete_cookie("shop_token")
    return result


@router.get("/")
async def catalog(request: Request, client=Depends(api)):
    products = (await client.get("products")).raise_for_status().json()
    return page(request, "catalog.html", products=products)


@router.get("/products/new")
@router.get("/products/{pid:int}/edit")
async def editor(request: Request, client=Depends(api)):
    pid = request.path_params.get("pid")
    if not getattr(request.state, "user", None):
        return redirect("/login")
    if request.state.user["role"] != RoleType.ADMIN:
        return page(request, "error.html", 403, error="Доступ только для администратора.")
    product = None
    if pid is not None:
        product = (await client.get(f"products/{pid}")).raise_for_status().json()
    return page(request, "editor.html", product=product)


@router.post("/products/new")
@router.post("/products/{pid:int}/edit")
async def save(request: Request, client=Depends(api)):
    pid = request.path_params.get("pid")
    form = await request.form()
    data = {key: form.get(key, "").strip() for key in ("name", "price", "in_stock")}
    if pid is None:
        response = await client.post("products", json=data)
    else:
        response = await client.put(f"products/{pid}", json=data)
    product = response.raise_for_status().json()
    return redirect(f"/products/{product['id']}")


@router.get("/products/{pid:int}")
async def card(request: Request, pid: int, client=Depends(api)):
    product = (await client.get(f"products/{pid}")).raise_for_status().json()
    return page(request, "card.html", product=product)


@router.post("/products/{pid:int}/buy")
async def buy(request: Request, pid: int, client=Depends(api)):
    form = await request.form()
    response = await client.post("cart/items", json={"id_product": pid, "count": form.get("count")})
    response.raise_for_status()
    return redirect("/cart")


@router.post("/cart/{item_id:int}/remove")
async def remove(item_id: int, client=Depends(api)):
    (await client.delete(f"cart/items/{item_id}")).raise_for_status()
    return redirect("/cart")


@router.get("/cart")
@router.post("/cart/coupon")
async def cart(request: Request, client=Depends(api)):
    basket = (await client.get("cart")).raise_for_status().json()
    code, discount = "", None
    if request.method == "POST":
        code = (await request.form()).get("coupon_code", "").strip()
        response = await client.post("cart/coupon", json={"coupon_code": code})
        discount = response.raise_for_status().json()
    return page(request, "cart.html", rows=basket["items"], total=basket["total"], code=code, discount=discount)


@router.post("/checkout")
async def checkout(request: Request, client=Depends(api)):
    code = (await request.form()).get("coupon_code", "").strip()
    response = await client.post("orders", json={"coupon_code": code} if code else None)
    order = response.raise_for_status().json()
    return redirect(f"/orders#order-{order['id']}")


@router.get("/orders")
async def orders(request: Request, client=Depends(api)):
    rows = (await client.get("orders")).raise_for_status().json()
    return page(request, "orders.html", orders=sorted(rows, key=lambda x: x["id"], reverse=True))


@router.post("/orders/status")
async def change_status(request: Request, client=Depends(api)):
    form = await request.form()
    number = form.get("number", "")
    if not number.isdecimal():
        return page(request, "error.html", 400, error="Введите номер заказа.")
    response = await client.patch(f"orders/{number}/status", json={"status": form.get("status")})
    order = response.raise_for_status().json()
    return redirect(f"/orders?updated={order['id']}")
