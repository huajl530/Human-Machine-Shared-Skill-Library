import json
import time
import lark_oapi as lark
from lark_oapi.ws import Client
from lark_oapi import LogLevel

APP_ID = "cli_44"
APP_SECRET = "fi2wiiU4444444"


def handle_message(data: lark.ws.WsMessage):
    try:
        if data.event_type != "im.message.receive_v1":
            return

        event = data.event
        message = event.get("message", {})
        content = json.loads(message.get("content", "{}"))

        if message.get("message_type") != "text":
            return

        user_text = content.get("text", "").strip()
        print("📩 收到消息:", user_text)

    except Exception as e:
        print("处理消息异常:", e)


def start_ws():

    ws_client = Client(
        app_id=APP_ID,
        app_secret=APP_SECRET,
        event_handler=handle_message,
        log_level=LogLevel.INFO
    )

    print("🚀 飞书长连接启动成功")
    ws_client.start()


if __name__ == "__main__":
    while True:
        try:
            start_ws()
        except Exception as e:
            print("❌ WS 崩溃，5秒后重启:", e)
            time.sleep(5)
