# Магазин рыболовных товаров «РыбалОчка» — Лабораторные работы по курсу «Технологии сетевого программирования»

Репозиторий содержит поэтапную хронологию разработки распределённого веб-приложения интернет-магазина рыболовных товаров **«РыбалОчка»** (ЛР1–ЛР6). Каждая папка содержит полную рабочую версию проекта на момент выполнения соответствующей лабораторной работы.

## Структура репозитория

| Папка | Тема лабораторной работы | Основные технологии и изменения |
| --- | --- | --- |
| **[ЛР1](./ЛР1)** | Проектирование БД и реализация слоя доступа к данным | PostgreSQL, SQLAlchemy, Alembic (`BD.py`, `models.py`, `CRUD_*.py`, `alembic/`, тестовые скрипты `data_test.py`, `work_test.py`) |
| **[ЛР2](./ЛР2)** | Разработка REST API | FastAPI, Pydantic (DTO в `diagrams/`), JWT-аутентификация (`auth.py`), роутеры `users`, `products`, `cart`, `orders`, `main.py` |
| **[ЛР3](./ЛР3)** | Сервисное взаимодействие с использованием gRPC | gRPC, Protocol Buffers: сервисы скидок (`discount.proto`, `grpc_server.py`) и лояльности (`loyalty.proto`, `loyalty_server.py`), таблицы `coupons` и `loyalty_accounts`, `routers/loyalty.py`, коллекция Postman `fishing_tests.json` |
| **[ЛР4](./ЛР4)** | Асинхронный обмен сообщениями и уведомления в реальном времени | RabbitMQ (`rabbit_producer.py`), Notification Service (`notification_service.py`), WebSocket-клиент (`ws_client.py`), публикация событий `order_created` и `order_status_updated` |
| **[ЛР5](./ЛР5)** | Контейнеризация и развёртывание распределённой системы | Docker, Docker Compose (`Dockerfile`, `docker-compose.yml`, `.env`, `nginx.docker.conf`), конфигурация сервисов через переменные окружения |
| **[ЛР6](./ЛР6)** | Пользовательский веб-интерфейс средствами серверного рендеринга (SSR) | Jinja2 (`templates/`, `static/`, `routers/web.py`), `demo.py`, дополнительные эндпоинты `PUT /api/products/{id}` и `DELETE /api/cart/items/{id}`, свойство `Cart.total` |

## Быстрый запуск итоговой версии (ЛР6)

```bash
cd ЛР6
docker compose up -d --build
docker compose exec api python demo.py
```

После запуска приложение доступно по адресу `http://localhost/` (через Nginx) или `http://localhost:8000/` (напрямую), Swagger UI — `http://localhost:8000/docs`.
