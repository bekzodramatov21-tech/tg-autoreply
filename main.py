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
SESSION_STRING = os.getenv("SESSION_STRING", "").strip()
REPLY_TEXT = os.getenv(
    "REPLY_TEXT",
    "Assalomu alaykum! Hozir bandman, tez orada javob beraman.",
).strip()
COOLDOWN_SECONDS = int(os.getenv("COOLDOWN_MINUTES", "60")) * 60

# Har bir foydalanuvchiga oxirgi javob yuborilgan vaqt
last_replied: dict[int, float] = {}


async def health_check(_request: web.Request) -> web.Response:
    """Render Web Service uchun health-check."""
    return web.Response(text="Telegram Auto-Reply Userbot is running!")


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


async def main() -> None:
    """Userbotni ishga tushiradi."""
    if not API_ID or not API_HASH or not SESSION_STRING:
        raise ValueError("API_ID, API_HASH va SESSION_STRING to'liq kiritilishi shart!")

    client = TelegramClient(StringSession(SESSION_STRING), API_ID, API_HASH)

    @client.on(events.NewMessage(incoming=True, func=lambda e: e.is_private))
    async def auto_reply_handler(event: events.NewMessage.Event) -> None:
        sender = await event.get_sender()
        if not sender or getattr(sender, "bot", False) or getattr(sender, "is_self", False):
            return

        user_id = sender.id
        now = time.monotonic()
        if now - last_replied.get(user_id, 0) < COOLDOWN_SECONDS:
            return

        last_replied[user_id] = now
        await event.reply(REPLY_TEXT)
        logging.info("Avto-javob yuborildi -> user_id=%s", user_id)

    await start_web_server()
    await client.start()
    logging.info("Telegram Auto-Reply Userbot ishga tushdi!")
    await client.run_until_disconnected()


if __name__ == "__main__":
    asyncio.run(main())
