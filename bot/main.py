"""Minimal standard-library Telegram API client and polling/webhook runner."""

import json
import os
import threading
import time
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer
from typing import Any, Dict, Optional

from bot.intake import LeadIntakeManager


class TelegramClient:
    """Thin wrapper over Telegram Bot HTTP API using urllib."""

    def __init__(self, token: str) -> None:
        self.token = token
        self.base_url = f"https://api.telegram.org/bot{token}"

    def call(self, method: str, payload: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        data = json.dumps(payload).encode("utf-8") if payload is not None else None
        headers = {"Content-Type": "application/json"} if data else {}
        req = urllib.request.Request(f"{self.base_url}/{method}", data=data, headers=headers)
        with urllib.request.urlopen(req, timeout=25) as resp:
            return json.loads(resp.read().decode("utf-8"))

    def send_message(self, chat_id: str, text: str) -> Dict[str, Any]:
        return self.call("sendMessage", {"chat_id": chat_id, "text": text})


def start_webhook_server(
    client: TelegramClient,
    admin_chat_id: str,
    host: str,
    port: int,
    secret: str,
) -> HTTPServer:
    """Start background HTTP webhook server for external alert triggers."""

    class Handler(BaseHTTPRequestHandler):
        def do_POST(self) -> None:
            if self.path != "/notify":
                self.send_response(404)
                self.end_headers()
                return
            if secret and self.headers.get("X-Webhook-Secret") != secret:
                self.send_response(401)
                self.end_headers()
                return
            length = int(self.headers.get("Content-Length", "0"))
            raw = self.rfile.read(length).decode("utf-8", errors="replace")
            try:
                body = json.loads(raw)
                title = body.get("title", "Webhook Alert")
                message = body.get("message", raw)
                client.send_message(admin_chat_id, f"[{title}]\n{message}")
                self.send_response(200)
                self.end_headers()
                self.wfile.write(b'{"ok":true}')
            except Exception as exc:
                self.send_response(400)
                self.end_headers()
                self.wfile.write(json.dumps({"ok": False, "error": str(exc)}).encode("utf-8"))

        def log_message(self, format: str, *args: Any) -> None:
            return

    server = HTTPServer((host, port), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server


def run_polling() -> None:
    token = os.environ["TELEGRAM_BOT_TOKEN"]
    admin_chat_id = os.environ["ADMIN_CHAT_ID"]
    host = os.environ.get("WEBHOOK_HOST", "127.0.0.1")
    port = int(os.environ.get("WEBHOOK_PORT", "8080"))
    secret = os.environ.get("WEBHOOK_SECRET", "")

    client = TelegramClient(token)
    intake = LeadIntakeManager()
    start_webhook_server(client, admin_chat_id, host, port, secret)

    offset = 0
    while True:
        try:
            res = client.call("getUpdates", {"offset": offset, "timeout": 15})
            for upd in res.get("result", []):
                offset = upd["update_id"] + 1
                msg = upd.get("message")
                if not msg or "text" not in msg:
                    continue
                chat_id = str(msg["chat"]["id"])
                user = msg.get("from", {})
                reply, alert = intake.handle_message(
                    user_id=int(user.get("id", chat_id)),
                    username=user.get("username", ""),
                    text=msg["text"],
                )
                client.send_message(chat_id, reply)
                if alert:
                    client.send_message(admin_chat_id, alert)
        except urllib.error.URLError:
            time.sleep(3)


if __name__ == "__main__":
    run_polling()
