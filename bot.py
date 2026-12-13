"""One-shot Uzbek-only meeting reminder sender for the Razbor Telegram bot.

Run this script from the same directory as participants.json, with
TELEGRAM_BOT_TOKEN set in the environment. It intentionally does NOT store
sent flags: every run sends the reminder again to all completed Uzbek users.
It uses sendMessage only (no polling), so it can be run while the main bot is
running with the same Telegram bot token.
"""

import asyncio
import json
import os
import sys
from pathlib import Path

from telegram import Bot, InlineKeyboardButton, InlineKeyboardMarkup

TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN")
DATA_FILE = Path(__file__).resolve().with_name("participants.json")
ADMIN_IDS = {5257228897}

MESSAGE_UZ = (
    "🤎 Bugun «Разбор» kitob klubida uchrashamiz!\n\n"
    "📅 Yakshanba, 13-dekabr, 2026-yil\n"
    "🕑 Boshlanishi: 14:00\n"
    "📍 Samarqand shahri, Farhod ko‘chasi, 35-uy\n\n"
    "Sizni kutamiz! Iltimos, kelishingizni tasdiqlang."
)

KEYBOARD_UZ = InlineKeyboardMarkup([
    [InlineKeyboardButton("✅ Ha, kelaman", callback_data="event_attend_yes")],
    [InlineKeyboardButton("❌ Afsuski, bora olmayman", callback_data="event_attend_no")],
])


def load_participants():
    if not DATA_FILE.exists():
        raise FileNotFoundError(
            f"participants.json topilmadi: {DATA_FILE}\n"
            "Skriptni asosiy bot va participants.json turgan papkaga joylashtiring."
        )
    with DATA_FILE.open("r", encoding="utf-8") as file:
        data = json.load(file)
    if not isinstance(data, dict):
        raise ValueError("participants.json ichidagi ma’lumot dict formatida emas.")
    return data


async def main():
    if not TOKEN:
        raise RuntimeError("TELEGRAM_BOT_TOKEN environment variable sozlanmagan.")

    participants = load_participants()
    targets = []
    for user_id, person in participants.items():
        if not isinstance(person, dict):
            continue
        if person.get("language") == "uz" and person.get("completed"):
            try:
                targets.append(int(user_id))
            except (TypeError, ValueError):
                print(f"Noto‘g‘ri Telegram ID, o‘tkazib yuborildi: {user_id}")

    if not targets:
        print("Tugallangan anketaga ega o‘zbek tilidagi ishtirokchilar topilmadi.")
        return

    sent = failed = 0
    async with Bot(token=TOKEN) as bot:
        for user_id in targets:
            try:
                await bot.send_message(
                    chat_id=user_id,
                    text=MESSAGE_UZ,
                    reply_markup=KEYBOARD_UZ,
                )
                sent += 1
                await asyncio.sleep(0.05)
            except Exception as exc:
                failed += 1
                print(f"Yuborilmadi ({user_id}): {exc}")

    print("O‘zbek guruhi uchun eslatma yuborish yakunlandi.")
    print(f"Yuborildi: {sent}")
    print(f"Xatolar: {failed}")
    print("Eslatma: keyingi ishga tushirishda yana barcha o‘zbek ishtirokchilariga yuboriladi.")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except Exception as error:
        print(f"XATO: {error}", file=sys.stderr)
        sys.exit(1)
