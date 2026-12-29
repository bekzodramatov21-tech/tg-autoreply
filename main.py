import asyncio
import logging
import os
import time

from aiohttp import web
from dotenv import load_dotenv
from telethon import TelegramClient, events
from telethon.sessions import StringSession

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)

API_ID = int(os.getenv("API_ID", "0").strip())
API_HASH = os.getenv("API_HASH", "").strip()
REPLY_TEXT = os.getenv(
    "REPLY_TEXT",
    "Assalomu alaykum! Hozir bandman, tez orada javob beraman.",
).strip()
COOLDOWN_SECONDS = int(os.getenv("COOLDOWN_MINUTES", "60")) * 60


async def health_check(_request: web.Request) -> web.Response:
    """Render Web Service uchun health-check."""
    return web.Response(text="Telegram Auto-Reply Userbot (Multi-Account) is running!")


async def start_web_server() -> None:
    """Render talab qilgan HTTP portni tinglaydi."""
    app = web.Application()
    app.router.add_get("/", health_check)
    app.router.add_get("/health", health_check)

    runner = web.AppRunner(app)
    await runner.setup()
    port = int(os.getenv("PORT", "10000"))
    site = web.TCPSite(runner, host="0.0.0.0", port=port)
    await site.start()
    logging.info("Health-check server 0.0.0.0:%s portida ishga tushdi", port)


async def run_account(label: str, session_string: str) -> None:
    """Bitta Telegram akkount uchun avto-javob userbotini ishga tushiradi."""
    client = TelegramClient(StringSession(session_string), API_ID, API_HASH)
    last_replied: dict[int, float] = {}

    @client.on(events.NewMessage(incoming=True, func=lambda e: e.is_private))
    async def auto_reply_handler(event: events.NewMessage.Event) -> None:
        logging.info("[%s] Kiruvchi xabar keldi -> chat_id=%s", label, event.chat_id)
        sender = await event.get_sender()
        if not sender or getattr(sender, "bot", False) or getattr(sender, "is_self", False):
            return

        user_id = sender.id
        now = time.monotonic()
        if now - last_replied.get(user_id, 0) < COOLDOWN_SECONDS:
            return

        last_replied[user_id] = now
        await client.send_message(event.chat_id, REPLY_TEXT)
        logging.info("[%s] Avto-javob yuborildi -> user_id=%s", label, user_id)

    await client.start()
    await client.get_dialogs(limit=10)
    logging.info("[%s] Userbot muvaffaqiyatli ishga tushdi!", label)
    await client.run_until_disconnected()


async def main() -> None:
    """Barcha sozlangan akkountlarni parallel ishga tushiradi."""
    if not API_ID or not API_HASH:
        raise ValueError("API_ID va API_HASH kiritilishi shart!")

    accounts: list[tuple[str, str]] = []
    for idx in (1, 2):
        session = os.getenv(f"SESSION_STRING_{idx}", "").strip()
        if session and session != f"your_session_string_{idx}_here":
            accounts.append((f"Akkount-{idx}", session))

    if not accounts:
        raise ValueError("Kamida SESSION_STRING_1 kiritilishi shart!")

    await start_web_server()
    await asyncio.gather(*(run_account(label, sess) for label, sess in accounts))


if __name__ == "__main__":
    asyncio.run(main())
