import json
import os
import pika

RABBITMQ_HOST = os.getenv("RABBITMQ_HOST", "127.0.0.1")
QUEUE_NAME = "order_events"


def publish_event(event_type: str, user_id: int, payload: dict):
    """Публикует JSON-событие в очередь RabbitMQ."""
    message = {
        "event_type": event_type,
        "user_id": user_id,
        "payload": payload,
    }

    try:
        connection = pika.BlockingConnection(
            pika.ConnectionParameters(host=RABBITMQ_HOST)
        )
        channel = connection.channel()

        channel.queue_declare(queue=QUEUE_NAME, durable=True)

        channel.basic_publish(
            exchange="",  
            routing_key=QUEUE_NAME,
            body=json.dumps(message, ensure_ascii=False).encode("utf-8"),
            properties=pika.BasicProperties(
                delivery_mode=2 
            ),
        )
        connection.close()
        print(f"[RabbitMQ Producer] Отправлено событие '{event_type}' для user_id={user_id}")
    except Exception as e:
        print(f"[RabbitMQ Producer] Ошибка отправки события: {e}")