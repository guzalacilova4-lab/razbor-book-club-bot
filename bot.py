import json
import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, CallbackQueryHandler, ContextTypes
)

TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
DATA_FILE = "participants.json"
ADMIN_IDS = [5257228897]

# Kitoblar ro‘yxati — Guzal yuborgan o‘zbek guruhi uchun tasdiqlangan variantlar.
BOOKS = [
    "Qo‘rqma — Javlon Jovliyev",
    "Qo‘zichoqlar sukunati — Tomas Xarris",
    "Ishqqa oid 40 qoida — Elif Shafaq",
    "O‘tkan kunlar — Abdulla Qodiriy",
    "Odam bo‘lish qiyin — O‘lmas Umarbekov",
]

DAYS = [
    ("Dushanba", "mon"),
    ("Seshanba", "tue"),
    ("Chorshanba", "wed"),
    ("Payshanba", "thu"),
    ("Juma", "fri"),
    ("Shanba", "sat"),
    ("Yakshanba", "sun"),
]
TIMES = ["11:00", "14:00", "16:00"]

WELCOME_UZ = (
    "Assalomu alaykum! 📚\n"
    "«Разбор» kitobxonlar klubining o‘zbek guruhiga xush kelibsiz!\n"
    "Birinchi uchrashuvimizni rejalashtiryapmiz. Agar kun, vaqt va kitobni "
    "tezroq tanlasak, shu yakshanba kuni uchrashishimiz mumkin! 😊\n"
    "Keling, birgalikda tanlaymiz. Boshladik!"
)

def load_data():
    if not os.path.exists(DATA_FILE):
        return {}
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data if isinstance(data, dict) else {}
    except (json.JSONDecodeError, OSError):
        return {}

def save_data(data):
    tmp = DATA_FILE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    os.replace(tmp, DATA_FILE)

def kb(rows):
    return InlineKeyboardMarkup(rows)

def new_person():
    return {
        "language": None,
        "reading_language": None,
        "completed": False,
        "poll_started": False,
        "poll_completed": False,
    }

def get_person(data, user_id):
    key = str(user_id)
    if key not in data:
        data[key] = new_person()
    else:
        # Preserve all fields from the previous bot version.
        data[key].setdefault("poll_started", False)
        data[key].setdefault("poll_completed", False)
    return data[key]

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    data = load_data()
    person = get_person(data, update.effective_user.id)

    # Existing completed participants do not receive unsolicited messages.
    if person.get("completed"):
        save_data(data)
        return

    save_data(data)
    await update.message.reply_text(
        "📚 «Разбор» kitob klubiga xush kelibsiz!\n\n"
        "Bot tilini tanlang / Выберите язык бота:",
        reply_markup=kb([
            [InlineKeyboardButton("🇺🇿 O‘zbekcha", callback_data="lang_uz")],
            [InlineKeyboardButton("🇷🇺 Русский", callback_data="lang_ru")],
            [InlineKeyboardButton("🇬🇧 English", callback_data="lang_en")],
        ])
    )

async def show_reading_question(query, lang):
    questions = {
        "uz": ("Kitoblarni qaysi tilda o‘qish va muhokama qilish sizga qulay?",
               ["Rus tili", "O‘zbek tili", "Ingliz tili", "Farqi yo‘q"]),
        "ru": ("На каком языке вам удобнее читать и обсуждать книги?",
               ["Русский", "Узбекский", "Английский", "Без разницы"]),
        "en": ("Which language would you prefer to read and discuss books in?",
               ["Russian", "Uzbek", "English", "No preference"]),
    }
    question, options = questions[lang]
    await query.edit_message_text(
        question,
        reply_markup=kb([
            [InlineKeyboardButton(label, callback_data=f"read_{i}")]
            for i, label in enumerate(options)
        ])
    )

async def begin_uz_poll(message, user_id, data):
    person = data[str(user_id)]
    if person.get("poll_started") or person.get("poll_completed"):
        return
    person["poll_started"] = True
    person["poll_step"] = "day"
    save_data(data)
    await message.reply_text(
        WELCOME_UZ,
        reply_markup=kb([
            [InlineKeyboardButton(day, callback_data=f"day_{key}")]
            for day, key in DAYS
        ])
    )
    await message.reply_text("📅 Sizga haftaning qaysi kuni qulay?")

async def callback_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id
    data = load_data()
    person = get_person(data, user_id)
    action = query.data

    if action.startswith("lang_"):
        lang = action.split("_", 1)[1]
        if lang not in ("uz", "ru", "en"):
            return
        person["language"] = lang
        save_data(data)
        await show_reading_question(query, lang)
        return

    if action.startswith("read_"):
        lang = person.get("language")
        if lang not in ("uz", "ru", "en"):
            return
        index = int(action.split("_", 1)[1])
        options = {
            "uz": ["Rus tili", "O‘zbek tili", "Ingliz tili", "Farqi yo‘q"],
            "ru": ["Русский", "Узбекский", "Английский", "Без разницы"],
            "en": ["Russian", "Uzbek", "English", "No preference"],
        }
        if not 0 <= index < len(options[lang]):
            return
        person["reading_language"] = options[lang][index]
        person["completed"] = True
        save_data(data)

        # Russian/English participants receive nothing after the questionnaire.
        if lang != "uz":
            await query.edit_message_text(" ")
            return

        # New Uzbek participants continue immediately to the poll.
        if not person.get("poll_started") and not person.get("poll_completed"):
            person["poll_started"] = True
            person["poll_step"] = "day"
            for field in ("preferred_day", "preferred_time", "preferred_book", "attendance_intention", "payment_preference"):
                person.pop(field, None)
            save_data(data)
            await query.edit_message_text(WELCOME_UZ)
            await context.bot.send_message(
                chat_id=user_id,
                text="📅 Sizga haftaning qaysi kuni qulay?",
                reply_markup=kb([
                    [InlineKeyboardButton(day, callback_data=f"day_{key}")]
                    for day, key in DAYS
                ])
            )
        return

    # Poll callbacks are only available to Uzbek-language participants.
    if person.get("language") != "uz" or not person.get("completed"):
        return
    if person.get("poll_completed"):
        await query.answer("Javoblaringiz allaqachon saqlangan.", show_alert=True)
        return

    if action.startswith("day_"):
        day_key = action.split("_", 1)[1]
        day = next((label for label, key in DAYS if key == day_key), None)
        if not day:
            return
        person["preferred_day"] = day
        person["poll_step"] = "time"
        save_data(data)
        await query.edit_message_text(
            "🕒 Uchrashuv uchun qaysi vaqt sizga qulay?",
            reply_markup=kb([
                [InlineKeyboardButton(t, callback_data=f"time_{i}")]
                for i, t in enumerate(TIMES)
            ])
        )
        return

    if action.startswith("time_"):
        index = int(action.split("_", 1)[1])
        if not 0 <= index < len(TIMES):
            return
        person["preferred_time"] = TIMES[index]
        person["poll_step"] = "book"
        save_data(data)
        await query.edit_message_text(
            "📚 Qaysi kitobni birgalikda o‘qishni va muhokama qilishni xohlaysiz?",
            reply_markup=kb([
                [InlineKeyboardButton(book, callback_data=f"book_{i}")]
                for i, book in enumerate(BOOKS)
            ])
        )
        return

    if action.startswith("book_"):
        index = int(action.split("_", 1)[1])
        if not 0 <= index < len(BOOKS):
            return
        person["preferred_book"] = BOOKS[index]
        person["poll_step"] = "attendance"
        save_data(data)
        await query.edit_message_text(
            "🤎 Birinchi uchrashuvimizga albatta kelasizmi?",
            reply_markup=kb([
                [InlineKeyboardButton("Ha, albatta! 😊", callback_data="attend_yes")],
                [InlineKeyboardButton("Hozircha aniq ayta olmayman", callback_data="attend_maybe")],
                [InlineKeyboardButton("Yo‘q, bu safar qatnasha olmayman", callback_data="attend_no")],
            ])
        )
        return

    if action.startswith("attend_"):
        attendance = {
            "attend_yes": "Ha, albatta",
            "attend_maybe": "Hozircha aniq emas",
            "attend_no": "Yo‘q",
        }.get(action)
        if not attendance:
            return
        person["attendance_intention"] = attendance
        person["poll_step"] = "payment_preference"
        save_data(data)
        await query.edit_message_text(
            "💳 Siz uchun qaysi to‘lov turi qulay?",
            reply_markup=kb([
                [InlineKeyboardButton("Bir martalik — 70 000 so‘m", callback_data="plan_single")],
                [InlineKeyboardButton("Oylik abonement — 180 000 so‘m", callback_data="plan_monthly")],
            ])
        )
        return

    if action in ("plan_single", "plan_monthly"):
        person["payment_preference"] = (
            "Bir martalik — 70 000 so‘m"
            if action == "plan_single"
            else "Oylik abonement — 180 000 so‘m"
        )
        person["poll_completed"] = True
        person["poll_step"] = "done"
        save_data(data)
        await query.edit_message_text(
            "Rahmat! Javoblaringiz saqlandi. 🤎\n"
            "Uchrashuvimizga tayyorgarlik ko‘rish uchun javoblaringizni "
            "inobatga olamiz. Tez orada batafsil ma’lumot beramiz! 📚"
        )
        return

async def send_uz_poll(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Send the new poll once to already-registered Uzbek participants only."""
    if update.effective_user.id not in ADMIN_IDS:
        await update.message.reply_text("Bu buyruq faqat tashkilotchi uchun.")
        return

    data = load_data()
    sent = failed = skipped = 0
    for user_key, person in data.items():
        if (
            person.get("language") != "uz"
            or not person.get("completed")
            or person.get("poll_started")
            or person.get("poll_completed")
        ):
            skipped += 1
            continue

        try:
            person["poll_started"] = True
            person["poll_step"] = "day"
            save_data(data)
            await context.bot.send_message(
                chat_id=int(user_key),
                text=WELCOME_UZ + "\n\n📅 Sizga haftaning qaysi kuni qulay?",
                reply_markup=kb([
                    [InlineKeyboardButton(day, callback_data=f"day_{key}")]
                    for day, key in DAYS
                ])
            )
            sent += 1
        except Exception as exc:
            person["poll_started"] = False
            save_data(data)
            print(f"Could not send poll to {user_key}: {exc}")
            failed += 1

    await update.message.reply_text(
        f"Uzbek guruhiga yuborildi: {sent}\n"
        f"Yuborilmadi: {failed}\n"
        f"O‘tkazib yuborildi: {skipped}"
    )

async def poll_results(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id not in ADMIN_IDS:
        await update.message.reply_text("Bu buyruq faqat tashkilotchi uchun.")
        return

    data = load_data()
    uzbek = [
        p for p in data.values()
        if p.get("language") == "uz" and p.get("completed")
    ]

    def tally(field):
        counts = {}
        for p in uzbek:
            value = p.get(field)
            if value:
                counts[value] = counts.get(value, 0) + 1
        return counts

    lines = [
        "📊 «РАЗБОР» — O‘ZBEK GURUHI",
        f"Anketani to‘ldirganlar: {len(uzbek)}",
        f"So‘rovni tugatganlar: {sum(bool(p.get('poll_completed')) for p in uzbek)}",
        "",
        "📅 Kunlar:",
    ]
    lines += [f"• {k}: {v}" for k, v in tally("preferred_day").items()] or ["• Hozircha javob yo‘q"]
    lines += ["", "🕒 Vaqtlar:"]
    lines += [f"• {k}: {v}" for k, v in tally("preferred_time").items()] or ["• Hozircha javob yo‘q"]
    lines += ["", "📚 Kitoblar:"]
    lines += [f"• {k}: {v}" for k, v in tally("preferred_book").items()] or ["• Hozircha javob yo‘q"]
    lines += ["", "🙋‍♀️ Kelish niyati:"]
    lines += [f"• {k}: {v}" for k, v in tally("attendance_intention").items()] or ["• Hozircha javob yo‘q"]
    lines += ["", "💳 To‘lov turi:"]
    lines += [f"• {k}: {v}" for k, v in tally("payment_preference").items()] or ["• Hozircha javob yo‘q"]

    await update.message.reply_text("\n".join(lines))


async def test_uz(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Send a private, admin-only Uzbek poll preview without changing participants.json."""
    if update.effective_user.id not in ADMIN_IDS:
        await update.message.reply_text("Bu buyruq faqat tashkilotchi uchun.")
        return

    context.user_data["test_poll"] = {}
    await update.message.reply_text(
        "🧪 TEST REJIMI — bu javoblar asosiy ishtirokchilar ro‘yxatiga saqlanmaydi.\n\n"
        + WELCOME_UZ
        + "\n\n📅 Sizga haftaning qaysi kuni qulay?",
        reply_markup=kb([
            [InlineKeyboardButton(day, callback_data=f"test_day_{key}")]
            for day, key in DAYS
        ])
    )

async def test_poll_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Private test flow; answers stay only in the admin's temporary bot session."""
    query = update.callback_query
    await query.answer()
    if query.from_user.id not in ADMIN_IDS:
        return

    answers = context.user_data.setdefault("test_poll", {})
    action = query.data

    if action.startswith("test_day_"):
        key = action.rsplit("_", 1)[1]
        day = next((label for label, value in DAYS if value == key), None)
        if not day:
            return
        answers["day"] = day
        await query.edit_message_text(
            "🕒 Uchrashuv uchun qaysi vaqt sizga qulay?",
            reply_markup=kb([
                [InlineKeyboardButton(t, callback_data=f"test_time_{i}")]
                for i, t in enumerate(TIMES)
            ])
        )
    elif action.startswith("test_time_"):
        i = int(action.rsplit("_", 1)[1])
        if not 0 <= i < len(TIMES):
            return
        answers["time"] = TIMES[i]
        await query.edit_message_text(
            "📚 Qaysi kitobni birgalikda o‘qishni va muhokama qilishni xohlaysiz?",
            reply_markup=kb([
                [InlineKeyboardButton(book, callback_data=f"test_book_{i}")]
                for i, book in enumerate(BOOKS)
            ])
        )
    elif action.startswith("test_book_"):
        i = int(action.rsplit("_", 1)[1])
        if not 0 <= i < len(BOOKS):
            return
        answers["book"] = BOOKS[i]
        await query.edit_message_text(
            "🤎 Birinchi uchrashuvimizga albatta kelasizmi?",
            reply_markup=kb([
                [InlineKeyboardButton("Ha, albatta! 😊", callback_data="test_attend_yes")],
                [InlineKeyboardButton("Hozircha aniq ayta olmayman", callback_data="test_attend_maybe")],
                [InlineKeyboardButton("Yo‘q, bu safar qatnasha olmayman", callback_data="test_attend_no")],
            ])
        )
    elif action.startswith("test_attend_"):
        answers["attendance"] = {
            "test_attend_yes": "Ha, albatta",
            "test_attend_maybe": "Hozircha aniq emas",
            "test_attend_no": "Yo‘q",
        }[action]
        await query.edit_message_text(
            "💳 Siz uchun qaysi to‘lov turi qulay?",
            reply_markup=kb([
                [InlineKeyboardButton("Bir martalik — 70 000 so‘m", callback_data="test_plan_single")],
                [InlineKeyboardButton("Oylik abonement — 180 000 so‘m", callback_data="test_plan_monthly")],
            ])
        )
    elif action in ("test_plan_single", "test_plan_monthly"):
        answers["payment"] = (
            "Bir martalik — 70 000 so‘m"
            if action == "test_plan_single"
            else "Oylik abonement — 180 000 so‘m"
        )
        await query.edit_message_text(
            "🧪 Test yakunlandi! Javoblaringiz asosiy bazaga yozilmadi.\n\n"
            f"Kun: {answers.get('day')}\n"
            f"Vaqt: {answers.get('time')}\n"
            f"Kitob: {answers.get('book')}\n"
            f"Kelish: {answers.get('attendance')}\n"
            f"To‘lov turi: {answers.get('payment')}"
        )
        context.user_data.pop("test_poll", None)

def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("send_uz_poll", send_uz_poll))
    app.add_handler(CommandHandler("poll_results", poll_results))
    app.add_handler(CommandHandler("stats", poll_results))  # старое имя команды статистики
    app.add_handler(CommandHandler("test_uz", test_uz))
    app.add_handler(CallbackQueryHandler(test_poll_handler, pattern=r"^test_"))
    app.add_handler(CallbackQueryHandler(callback_handler))
    print("«Разбор» bot ishga tushdi!")
    app.run_polling()

if __name__ == "__main__":
    main()
