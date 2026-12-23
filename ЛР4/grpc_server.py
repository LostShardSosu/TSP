from concurrent import futures
import grpc
import discount_pb2
import discount_pb2_grpc

from BD import SessionLocal, engine
from models import Base, Coupon


def seed_coupons():
    """Создает таблицы и заполняет базовые промокоды, если таблица coupons пустая."""
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        if db.query(Coupon).count() == 0:
            default_coupons = [
                Coupon(code="FISH10", discount=0.10, is_active=True),
                Coupon(code="SUMMER20", discount=0.20, is_active=True),
                Coupon(code="VIP50", discount=0.50, is_active=True),
            ]
            db.add_all(default_coupons)
            db.commit()
            print("[Discount gRPC] Базовые промокоды добавлены в PostgreSQL.")
    finally:
        db.close()


class MyDiscountService(discount_pb2_grpc.DiscountServiceServicer):

    def ApplyCoupon(self, request: discount_pb2.DiscountRequest, context):
        print(f"[Discount gRPC] Запрос от user_id={request.user_id}: купон '{request.coupon_code}', сумма {request.original_price}")

        db = SessionLocal()
        try:
            coupon = (
                db.query(Coupon)
                .filter(Coupon.code == request.coupon_code, Coupon.is_active == True)
                .first()
            )

            if coupon:
                discount_val = float(coupon.discount)
                price_after = round(request.original_price * (1 - discount_val), 2)
                print(f"[Discount gRPC] Купон применен: -{int(discount_val * 100)}%, итог: {price_after}")
                return discount_pb2.DiscountResponse(
                    price_before=request.original_price,
                    sale=discount_val,
                    price_after_sale=price_after,
                    is_sale_work=True,
                    text_message="Скидка применена успешно!",
                )

            print("[Discount gRPC] Промокод не найден или неактивен.")
            return discount_pb2.DiscountResponse(
                price_before=request.original_price,
                sale=0.0,
                price_after_sale=request.original_price,
                is_sale_work=False,
                text_message="Такого промокода нет!",
            )
        finally:
            db.close()


def serve():
    seed_coupons()
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    discount_pb2_grpc.add_DiscountServiceServicer_to_server(MyDiscountService(), server)
    server.add_insecure_port("0.0.0.0:50051")
    server.start()
    print("Discount gRPC сервер запущен на порту 50051...")
    server.wait_for_termination()


if __name__ == "__main__":
    serve()