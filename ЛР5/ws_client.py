import asyncio
import json
import sys
import websockets


async def listen_notifications(user_id: int):
    uri = f"ws://127.0.0.1:8001/ws/{user_id}"
    print(f"[WS Client] Подключаемся к {uri}...")

    async with websockets.connect(uri) as websocket:
        print(f"[WS Client] Успешно подключено! Ждем уведомления для user_id={user_id}...\n")
        try:
            async for raw_message in websocket:
                data = json.loads(raw_message)
                print("=" * 55)
                print(f"НОВОЕ УВЕДОМЛЕНИЕ [{data.get('event_type')}]:")
                print(f"   {data.get('text')}")
                print("=" * 55 + "\n")
        except websockets.ConnectionClosed:
            print("[WS Client] Соединение закрыто сервером.")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        uid = int(sys.argv[1])
    else:
        uid = int(input("Введите user_id для получения уведомлений (например, 2): "))

    asyncio.run(listen_notifications(uid))