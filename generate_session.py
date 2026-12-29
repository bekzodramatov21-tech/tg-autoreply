import os
from dotenv import load_dotenv
from telethon.sync import TelegramClient
from telethon.sessions import StringSession

load_dotenv()


def main() -> None:
    """Telethon uchun bir martalik SESSION_STRING yaratadi."""
    api_id = int(input("API_ID ni kiriting: ").strip())
    api_hash = input("API_HASH ni kiriting: ").strip()

    with TelegramClient(StringSession(), api_id, api_hash) as client:
        session_string = client.session.save()
        print("\n✅ Tayyor! Quyidagi SESSION_STRING ni Render'ga kiriting:\n")
        print(session_string)
        print("\n⚠️ Bu matnni hech kimga bermang!")


if __name__ == "__main__":
    main()
