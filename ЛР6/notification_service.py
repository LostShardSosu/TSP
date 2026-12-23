import asyncio
from contextlib import asynccontextmanager
import json
import os

import aio_pika
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
import uvicorn

RABBITMQ_URL = os.getenv("RABBITMQ_URL", "amqp://guest:guest@127.0.0.1:5672/")
QUEUE_NAME = "order_events"


class ConnectionManager:
    """Хранит активные WebSocket-подключения, сгруппированные по user_id."""

    def __init__(self):
        self.active_connections: dict[int, list[WebSocket]] = {}

    async def connect(self, user_id: int, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.setdefault(user_id, []).append(websocket)
        print(f"[WebSocket] Клиент user_id={user_id} подключился. Всего сокетов: {len(self.active_connections[user_id])}")

    def disconnect(self, user_id: int, websocket: WebSocket):
        if user_id in self.active_connections:
            if websocket in self.active_connections[user_id]:
                self.active_connections[user_id].remove(websocket)
            if not self.active_connections[user_id]:
                del self.active_connections[user_id]
        print(f"[WebSocket] Клиент user_id={user_id} отключился.")

    async def send_to_user(self, user_id: int, notification: dict):
        connections = self.active_connections.get(user_id, [])
        if not connections:
            print(f"[Notification] Пользователь user_id={user_id} сейчас оффлайн — уведомление не доставлено по WS.")
            return

        for ws in list(connections):
            try:
                await ws.send_json(notification)
                print(f"[Notification] Уведомление отправлено в WebSocket для user_id={user_id}")
            except Exception:
                self.disconnect(user_id, ws)


manager = ConnectionManager()


def format_notification(event: dict) -> dict:
    """Превращает сырое событие из RabbitMQ в понятное уведомление для клиента."""
    event_type = event.get("event_type")
    payload = event.get("payload", {})

    if event_type == "order_created":
        text = (
            f"Заказ #{payload.get('order_id')} успешно оформлен! "
            f"Сумма: {payload.get('final_price')} руб. Статус: {payload.get('status')}."
        )
    elif event_type == "order_status_updated":
        text = (
            f"Статус вашего заказа #{payload.get('order_id')} изменен на: "
            f"{payload.get('new_status')}."
        )
    else:
        text = f"Новое событие: {event_type}"

    return {
        "event_type": event_type,
        "user_id": event.get("user_id"),
        "text": text,
        "details": payload,
    }


async def consume_rabbitmq():
    connection = await aio_pika.connect_robust(RABBITMQ_URL)
    async with connection:
        channel = await connection.channel()
        queue = await channel.declare_queue(QUEUE_NAME, durable=True)
        print(f"[RabbitMQ Consumer] Подписались на очередь '{QUEUE_NAME}', ждем события...")

        async with queue.iterator() as queue_iter:
            async for message in queue_iter:
                async with message.process():
                    raw_event = json.loads(message.body.decode("utf-8"))
                    print(f"[RabbitMQ Consumer] Получено событие: {raw_event}")

                    notification = format_notification(raw_event)
                    await manager.send_to_user(raw_event["user_id"], notification)


@asynccontextmanager
async def lifespan(app: FastAPI):
    consumer_task = asyncio.create_task(consume_rabbitmq())
    yield
    consumer_task.cancel()


app = FastAPI(title="Notification Service", lifespan=lifespan)


@app.websocket("/ws/{user_id}")
async def websocket_endpoint(websocket: WebSocket, user_id: int):
    await manager.connect(user_id, websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(user_id, websocket)


if __name__ == "__main__":
    uvicorn.run("notification_service:app", host="0.0.0.0", port=8001)