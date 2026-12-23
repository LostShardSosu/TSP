from concurrent import futures
import grpc
import loyalty_pb2
import loyalty_pb2_grpc

from BD import SessionLocal, engine
from models import Base, LoyaltyAccount

MAX_DISCOUNT_SHARE = 0.30

TIER_CASHBACK = {
    "BRONZE": 0.03,  # 3%
    "SILVER": 0.05,  # 5%
    "GOLD": 0.10,    # 10%
}


def resolve_tier(total_spent: float) -> str:
    if total_spent >= 15000:
        return "GOLD"
    if total_spent >= 5000:
        return "SILVER"
    return "BRONZE"


def get_or_create_account(db, user_id: int) -> LoyaltyAccount:
    account = db.query(LoyaltyAccount).filter(LoyaltyAccount.id_user == user_id).first()
    if not account:
        account = LoyaltyAccount(id_user=user_id, balance=0, total_spent=0, tier="BRONZE")
        db.add(account)
        db.commit()
        db.refresh(account)
    return account


class MyLoyaltyService(loyalty_pb2_grpc.LoyaltyServiceServicer):

    def CalculateEarnedPoints(self, request, context):
        print(f"[Loyalty gRPC] Начисление для user_id={request.user_id}, сумма={request.order_amount}")

        db = SessionLocal()
        try:
            account = get_or_create_account(db, request.user_id)
            earned = int(request.order_amount * TIER_CASHBACK[account.tier])

            account.balance += earned
            account.total_spent = float(account.total_spent) + request.order_amount
            account.tier = resolve_tier(float(account.total_spent))

            db.commit()
            db.refresh(account)

            tier_proto = loyalty_pb2.LoyaltyTier.Value(account.tier)
            print(f"[Loyalty gRPC] Начислено {earned} баллов. Уровень: {account.tier}, баланс: {account.balance}")

            return loyalty_pb2.EarnPointsResponse(
                earned_points=earned,
                tier=tier_proto,
                text_message=f"Начислено {earned} баллов. Текущий уровень: {account.tier}.",
            )
        finally:
            db.close()

    def RedeemPoints(self, request, context):
        print(f"[Loyalty gRPC] Списание {request.points_to_redeem} баллов для user_id={request.user_id}, сумма={request.order_amount}")

        db = SessionLocal()
        try:
            account = get_or_create_account(db, request.user_id)
            max_points = int(request.order_amount * MAX_DISCOUNT_SHARE)

            if account.balance >= request.points_to_redeem and request.points_to_redeem > 0:
                spent = min(request.points_to_redeem, max_points)
                account.balance -= spent
                db.commit()
                db.refresh(account)

                final_price = round(request.order_amount - spent, 2)
                print(f"[Loyalty gRPC] Списано {spent} баллов, новая цена: {final_price}, остаток: {account.balance}")

                return loyalty_pb2.RedeemPointsResponse(
                    price_before=request.order_amount,
                    redeemed_points=spent,
                    remaining_points=account.balance,
                    final_price=final_price,
                    is_redeemed=True,
                    text_message=f"Списано {spent} баллов.",
                )

            print("[Loyalty gRPC] Недостаточно баллов или некорректное количество.")
            return loyalty_pb2.RedeemPointsResponse(
                price_before=request.order_amount,
                redeemed_points=0,
                remaining_points=account.balance,
                final_price=request.order_amount,
                is_redeemed=False,
                text_message="Недостаточно баллов для списания.",
            )
        finally:
            db.close()


def serve():
    Base.metadata.create_all(bind=engine)
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    loyalty_pb2_grpc.add_LoyaltyServiceServicer_to_server(MyLoyaltyService(), server)
    server.add_insecure_port("0.0.0.0:50052")
    server.start()
    print("Loyalty gRPC сервер запущен на порту 50052...")
    server.wait_for_termination()


if __name__ == "__main__":
    serve()