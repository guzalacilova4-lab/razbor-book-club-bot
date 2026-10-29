import json
import os
from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
)
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    ContextTypes,
)

TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
DATA_FILE = "participants.json"

# Реквизиты для оплаты участия во встрече
PAYMENT_CARD = "9860080164026348"
PAYMENT_RECIPIENT = "Гузаль Ачилова"
MEETING_FEE = "50 000 сум"
ADMIN_IDS = [5257228897]

LANGUAGES = {
    "ru": "Русский",
    "uz": "O‘zbekcha",
    "en": "English",
}

TEXTS = {
    "ru": {
        "welcome": (
            "📚 Добро пожаловать в «Разбор»!\n\n"
            "Книги, интересные дискуссии, книжные игры "
            "и новые знакомства — всё это ждёт тебя в нашем клубе.\n\n"
            "Выбери язык общения с ботом:"
        ),
        "reading": "На каком языке тебе комфортнее читать и обсуждать книги?",
        "time": "🕒 Когда тебе удобно посещать встречи?\nМожно выбрать несколько вариантов.",
        "days": "📅 В какие дни недели тебе удобно встречаться?\nМожно выбрать несколько вариантов.",
        "done": (
            "📚 Спасибо за ответы!\n\n"
            "Мы формируем расписание книжного клуба «Разбор» "
            "и пока собираем информацию об участниках.\n\n"
            "Когда определим дату, время и место встречи, "
            "мы отправим тебе уведомление.\n\n"
            "А пока следи за новостями клуба и готовься "
            "к интересным книжным дискуссиям! ❤️"
        ),
        "choose": "Выбери вариант:",
        "saved": "Ответ сохранён!",
        "menu": "Что хочешь сделать?",
        "edit": "✏️ Изменить ответы",
        "channel": "📢 Telegram-канал",
        "reading_done": "Язык чтения",
        "time_done": "Время",
        "days_done": "Дни",
        "any": "🔄 Любой день",
        "finish": "✅ Подтвердить выбор",
        "back": "⬅️ Назад",
        "ask_time": "Выбери удобное время:",
        "ask_days": "Выбери удобные дни:",
        "saved_again": "Твои ответы обновлены!",
        "select_one": "Пожалуйста, выбери хотя бы один вариант.",
        "admin": "Эта команда доступна только организатору.",
        "stats": "📊 Участников в анкете: {count}",
        "rsvp_button": "✅ Я приду",
        "rsvp_saved": "Спасибо! Твоё участие отмечено. 🤎",
        "broadcast_usage": "Использование: /broadcast текст сообщения",
        "broadcast_done": "Рассылка завершена. Отправлено: {sent}, не удалось: {failed}.",
    },
    "uz": {
        "welcome": (
            "📚 «Разбор» kitob klubiga xush kelibsiz!\n\n"
            "Kitoblar, qiziqarli munozaralar, viktorinalar "
            "va yangi tanishuvlar sizni kutmoqda.\n\n"
            "Bot tilini tanlang:"
        ),
        "reading": "Kitoblarni qaysi tilda o‘qish va muhokama qilish sizga qulay?",
        "time": "🕒 Uchrashuvlarga qaysi vaqtda kelishingiz qulay?\nBir nechta variantni tanlashingiz mumkin.",
        "days": "📅 Haftaning qaysi kunlari sizga qulay?\nBir nechta variantni tanlashingiz mumkin.",
        "done": (
            "📚 Javoblaringiz uchun rahmat!\n\n"
            "«Разбор» kitob klubi uchrashuvlari jadvalini tuzmoqdamiz "
            "va hozircha ishtirokchilar haqida ma’lumot yig‘moqdamiz.\n\n"
            "Uchrashuv sanasi, vaqti va joyi aniqlangach, "
            "sizga xabar yuboramiz.\n\n"
            "Klub yangiliklarini kuzatib boring! ❤️"
        ),
        "choose": "Variantni tanlang:",
        "saved": "Javob saqlandi!",
        "menu": "Nima qilmoqchisiz?",
        "edit": "✏️ Javoblarni o‘zgartirish",
        "channel": "📢 Telegram kanal",
        "reading_done": "O‘qish tili",
        "time_done": "Vaqt",
        "days_done": "Kunlar",
        "any": "🔄 Istalgan kun",
        "finish": "✅ Tanlovni tasdiqlash",
        "back": "⬅️ Orqaga",
        "ask_time": "Qulay vaqtni tanlang:",
        "ask_days": "Qulay kunlarni tanlang:",
        "saved_again": "Javoblaringiz yangilandi!",
        "select_one": "Kamida bitta variantni tanlang.",
        "admin": "Bu buyruq faqat tashkilotchi uchun.",
        "stats": "📊 Anketani to‘ldirganlar: {count}",
        "rsvp_button": "✅ Men qatnashaman",
        "rsvp_saved": "Rahmat! Ishtirokingiz belgilandi. 🤎",
        "broadcast_usage": "Foydalanish: /broadcast xabar matni",
        "broadcast_done": "Xabar yuborildi. Yetkazildi: {sent}, yuborilmadi: {failed}.",
    },
    "en": {
        "welcome": (
            "📚 Welcome to Razbor Book Club!\n\n"
            "Books, interesting discussions, book games, "
            "and new friendships await you.\n\n"
            "Choose your bot language:"
        ),
        "reading": "Which language would you prefer to read and discuss books in?",
        "time": "🕒 What times work for you?\nYou can select more than one option.",
        "days": "📅 Which days of the week work for you?\nYou can select more than one option.",
        "done": (
            "📚 Thank you for your answers!\n\n"
            "We are planning the Razbor Book Club schedule "
            "and collecting participants' preferences.\n\n"
            "We will notify you when the meeting date, time, "
            "and location are confirmed.\n\n"
            "Stay tuned for club updates! ❤️"
        ),
        "choose": "Choose an option:",
        "saved": "Your answer has been saved!",
        "menu": "What would you like to do?",
        "edit": "✏️ Edit answers",
        "channel": "📢 Telegram channel",
        "reading_done": "Reading language",
        "time_done": "Time",
        "days_done": "Days",
        "any": "🔄 Any day",
        "finish": "✅ Confirm selection",
        "back": "⬅️ Back",
        "ask_time": "Choose convenient times:",
        "ask_days": "Choose convenient days:",
        "saved_again": "Your answers have been updated!",
        "select_one": "Please select at least one option.",
        "admin": "This command is available only to the organizer.",
        "stats": "📊 Completed questionnaires: {count}",
        "rsvp_button": "✅ I'll attend",
        "rsvp_saved": "Thank you! Your attendance has been recorded. 🤎",
        "broadcast_usage": "Usage: /broadcast message text",
        "broadcast_done": "Broadcast finished. Sent: {sent}, failed: {failed}.",
    },
}

READING_LANGS = {
    "ru": ["Русский", "Узбекский", "Английский", "Без разницы"],
    "uz": ["Rus tili", "O‘zbek tili", "Ingliz tili", "Farqi yo‘q"],
    "en": ["Russian", "Uzbek", "English", "No preference"],
}

TIMES = ["10:00–12:00", "14:00–17:00", "17:00–20:00"]
DAYS = [
    "Понедельник",
    "Вторник",
    "Среда",
    "Четверг",
    "Пятница",
    "Суббота",
    "Воскресенье",
]

def load_data():
    if not os.path.exists(DATA_FILE):
        return {}
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as file:
            return json.load(file)
    except (json.JSONDecodeError, OSError):
        return {}

def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=2)

def get_user_data(user_id):
    data = load_data()
    key = str(user_id)
    if key not in data:
        data[key] = {
            "language": "ru",
            "reading_language": None,
            "times": [],
            "days": [],
            "completed": False,
        }
        save_data(data)
    return data[key]

def keyboard(rows):
    return InlineKeyboardMarkup(rows)

def language_keyboard():
    return keyboard([
        [InlineKeyboardButton("🇷🇺 Русский", callback_data="lang_ru")],
        [InlineKeyboardButton("🇺🇿 O‘zbekcha", callback_data="lang_uz")],
        [InlineKeyboardButton("🇬🇧 English", callback_data="lang_en")],
    ])

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    get_user_data(user.id)
    await update.message.reply_text(
        TEXTS["ru"]["welcome"],
        reply_markup=language_keyboard(),
    )

async def show_reading_language(query, user_id):
    data = load_data()
    lang = data[str(user_id)]["language"]
    options = READING_LANGS[lang]
    rows = [
        [InlineKeyboardButton(option, callback_data=f"read_{i}")]
        for i, option in enumerate(options)
    ]
    await query.edit_message_text(
        TEXTS[lang]["reading"],
        reply_markup=keyboard(rows),
    )

async def show_times(query, user_id):
    data = load_data()
    lang = data[str(user_id)]["language"]
    selected = data[str(user_id)]["times"]
    rows = []
    for i, time in enumerate(TIMES):
        mark = "✅ " if time in selected else ""
        rows.append([
            InlineKeyboardButton(mark + time, callback_data=f"time_{i}")
        ])
    rows.append([
        InlineKeyboardButton(TEXTS[lang]["finish"], callback_data="time_done")
    ])
    await query.edit_message_text(
        TEXTS[lang]["time"],
        reply_markup=keyboard(rows),
    )

async def show_days(query, user_id):
    data = load_data()
    lang = data[str(user_id)]["language"]
    selected = data[str(user_id)]["days"]
    rows = []
    for i, day in enumerate(DAYS):
        mark = "✅ " if day in selected else ""
        rows.append([
            InlineKeyboardButton(mark + day, callback_data=f"day_{i}")
        ])
    rows.append([
        InlineKeyboardButton(TEXTS[lang]["any"], callback_data="day_any")
    ])
    rows.append([
        InlineKeyboardButton(TEXTS[lang]["finish"], callback_data="days_done")
    ])
    await query.edit_message_text(
        TEXTS[lang]["days"],
        reply_markup=keyboard(rows),
    )

async def show_menu(query, user_id):
    data = load_data()
    lang = data[str(user_id)]["language"]
    rows = [
        [InlineKeyboardButton(TEXTS[lang]["edit"], callback_data="edit")],
    ]
    await query.edit_message_text(
        TEXTS[lang]["done"],
        reply_markup=keyboard(rows),
    )

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id
    data = load_data()
    key = str(user_id)

    if key not in data:
        data[key] = {
            "language": "ru",
            "reading_language": None,
            "times": [],
            "days": [],
            "completed": False,
        }

    user = data[key]
    action = query.data

    if action.startswith("lang_"):
        user["language"] = action.split("_")[1]
        save_data(data)
        await show_reading_language(query, user_id)
        return

    lang = user["language"]

    if action.startswith("read_"):
        idx = int(action.split("_")[1])
        user["reading_language"] = READING_LANGS[lang][idx]
        save_data(data)
        await show_times(query, user_id)
        return

    if action.startswith("time_") and action != "time_done":
        idx = int(action.split("_")[1])
        chosen = TIMES[idx]
        if chosen in user["times"]:
            user["times"].remove(chosen)
        else:
            user["times"].append(chosen)
        save_data(data)
        await show_times(query, user_id)
        return

    if action == "time_done":
        if not user["times"]:
            await query.answer(TEXTS[lang]["select_one"], show_alert=True)
            return
        save_data(data)
        await show_days(query, user_id)
        return

    if action.startswith("day_") and action not in ("day_any", "days_done"):
        idx = int(action.split("_")[1])
        chosen = DAYS[idx]
        if chosen in user["days"]:
            user["days"].remove(chosen)
        else:
            user["days"].append(chosen)
        save_data(data)
        await show_days(query, user_id)
        return

    if action == "day_any":
        user["days"] = ["Любой день"]
        save_data(data)
        await show_days(query, user_id)
        return

    if action == "days_done":
        if not user["days"]:
            await query.answer(TEXTS[lang]["select_one"], show_alert=True)
            return
        user["completed"] = True
        save_data(data)
        await show_menu(query, user_id)
        return

    if action == "edit":
        user["completed"] = False
        save_data(data)
        await show_reading_language(query, user_id)
        return

async def stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id

    if user_id not in ADMIN_IDS:
        await update.message.reply_text(
            "Эта команда доступна только организатору."
        )
        return

    data = load_data()
    participants = [
        item for item in data.values()
        if item.get("completed")
    ]

    total = len(participants)

    reading_counts = {}
    time_counts = {time: 0 for time in TIMES}
    day_counts = {day: 0 for day in DAYS}
    any_day_count = 0

    for person in participants:
        language = person.get("reading_language") or "Не выбрано"
        reading_counts[language] = reading_counts.get(language, 0) + 1

        for time in person.get("times", []):
            if time in time_counts:
                time_counts[time] += 1

        for day in person.get("days", []):
            if day == "Любой день":
                any_day_count += 1
            elif day in day_counts:
                day_counts[day] += 1

    message = [
        "📊 СТАТИСТИКА «РАЗБОРА»",
        "",
        f"👥 Заполнили анкету: {total}",
        f"📅 Подтвердили участие во встрече: {sum(1 for p in participants if p.get('meeting_rsvp'))}",
        f"💳 Оплату подтвердили: {sum(1 for p in participants if p.get('paid'))}",
        f"🔔 Сообщили об оплате: {sum(1 for p in participants if p.get('payment_claimed'))}",
        "",
        "📚 Язык чтения:"
    ]

    if reading_counts:
        for language, count in reading_counts.items():
            message.append(f"• {language} — {count}")
    else:
        message.append("Пока нет ответов.")

    message.extend(["", "🕒 Удобное время:"])

    for time, count in time_counts.items():
        message.append(f"• {time} — {count}")

    message.extend(["", "📅 Удобные дни:"])

    for day, count in day_counts.items():
        message.append(f"• {day} — {count}")

    message.append(f"• Любой день — {any_day_count}")

    await update.message.reply_text("\n".join(message))
async def broadcast(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Admin-only broadcast to users who completed the registration questionnaire.
    Usage: /broadcast Your announcement text
    """
    user_id = update.effective_user.id

    if user_id not in ADMIN_IDS:
        await update.message.reply_text("Эта команда доступна только организатору.")
        return

    message_text = " ".join(context.args).strip()
    if not message_text:
        await update.message.reply_text(
            "Использование: /broadcast текст сообщения\\n\\n"
            "Например: /broadcast 📚 Первая встреча «Разбора» состоится..."
        )
        return

    data = load_data()
    recipients = [
        int(user_key)
        for user_key, person in data.items()
        if person.get("completed")
    ]

    reply_markup = keyboard([
        [InlineKeyboardButton("✅ Я приду / Men qatnashaman / I'll attend", callback_data="rsvp_yes")]
    ])

    sent = 0
    failed = 0
    for recipient_id in recipients:
        try:
            await context.bot.send_message(
                chat_id=recipient_id,
                text=message_text,
                reply_markup=reply_markup,
            )
            sent += 1
        except Exception as exc:
            print(f"Не удалось отправить сообщение пользователю {recipient_id}: {exc}")
            failed += 1

    await update.message.reply_text(
        f"Рассылка завершена.\\nОтправлено: {sent}\\nНе удалось: {failed}"
    )


async def rsvp_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    data = load_data()
    user_key = str(query.from_user.id)
    if user_key not in data:
        await query.answer("Сначала запусти бота через /start.", show_alert=True)
        return

    data[user_key]["meeting_rsvp"] = True
    save_data(data)
    lang = data[user_key].get("language", "ru")
    if lang not in PAYMENT_TEXTS:
        lang = "ru"
    paid_label = {
        "ru": "💸 Я оплатил(а)",
        "uz": "💸 To‘lov qildim",
        "en": "💸 I've paid",
    }[lang]
    await query.edit_message_text(
        PAYMENT_TEXTS[lang],
        reply_markup=keyboard([
            [InlineKeyboardButton(paid_label, callback_data="paid_request")]
        ]),
    )


MEETING_TEXTS = {
    "ru": (
        "📚 Первая встреча книжного клуба «Разбор»!\n\n"
        "Обсуждаем «Скотный двор» Джорджа Оруэлла.\n\n"
        "📅 31 октября, суббота\n"
        "🕔 17:00–20:00\n"
        "📍 Кафе Americano, Самарканд\n"
        "🗺 ул. Амира Темура, 154\n"
        "💳 Участие — 50 000 сум. Еда и напитки оплачиваются отдельно.\n\n"
        "Чтобы продолжить запись, нажмите «Я приду»."
    ),
    "uz": (
        "📚 «Разбор» kitob klubining ilk uchrashuvi!\n\n"
        "Jorj Oruellning «Molxona» asarini muhokama qilamiz.\n\n"
        "📅 31-oktabr, shanba\n"
        "🕔 17:00–20:00\n"
        "📍 Americano kafesi, Samarqand\n"
        "🗺 Amir Temur ko‘chasi, 154-uy\n"
        "💳 Ishtirok narxi — 50 000 so‘m. Taom va ichimliklar alohida to‘lanadi.\n\n"
        "Yozilishni davom ettirish uchun «Men qatnashaman» tugmasini bosing."
    ),
    "en": (
        "📚 The first Razbor Book Club meeting!\n\n"
        "We will discuss George Orwell's Animal Farm.\n\n"
        "📅 Saturday, 31 October\n"
        "🕔 17:00–20:00\n"
        "📍 Café Americano, Samarkand\n"
        "🗺 154 Amir Temur Street\n"
        "💳 Participation fee: 50,000 UZS. Food and drinks are paid separately.\n\n"
        "Press “I'll attend” to continue your registration."
    ),
}

PAYMENT_TEXTS = {
    "ru": (
        "💳 Оплата участия во встрече «Разбор»\n\n"
        f"Стоимость: {MEETING_FEE}\n"
        "Банк: HUMO\n"
        f"Получатель: {PAYMENT_RECIPIENT}\n"
        f"Номер карты: {PAYMENT_CARD}\n\n"
        "После перевода нажмите «Я оплатил(а)». "
        "Мы проверим поступление денег и подтвердим оплату вручную.\n\n"
        "☕ Еда и напитки оплачиваются отдельно."
    ),
    "uz": (
        "💳 «Разбор» uchrashuvi uchun to‘lov\n\n"
        f"Narxi: {MEETING_FEE}\n"
        "Karta turi: HUMO\n"
        f"Qabul qiluvchi: {PAYMENT_RECIPIENT}\n"
        f"Karta raqami: {PAYMENT_CARD}\n\n"
        "Pul o‘tkazganingizdan so‘ng «To‘lov qildim» tugmasini bosing. "
        "To‘lovni tekshirib, qo‘lda tasdiqlaymiz.\n\n"
        "☕ Taom va ichimliklar alohida to‘lanadi."
    ),
    "en": (
        "💳 Payment for the Razbor meeting\n\n"
        f"Fee: {MEETING_FEE}\n"
        "Card type: HUMO\n"
        f"Recipient: {PAYMENT_RECIPIENT}\n"
        f"Card number: {PAYMENT_CARD}\n\n"
        "After transferring the money, press “I've paid”. "
        "We will check the transfer and confirm payment manually.\n\n"
        "☕ Food and drinks are paid separately."
    ),
}

async def meeting(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Send the fixed meeting announcement in each participant's selected bot language."""
    user_id = update.effective_user.id
    if user_id not in ADMIN_IDS:
        await update.message.reply_text("Эта команда доступна только организатору.")
        return

    data = load_data()
    sent = failed = 0
    for user_key, person in data.items():
        if not person.get("completed"):
            continue
        lang = person.get("language", "ru")
        if lang not in MEETING_TEXTS:
            lang = "ru"
        label = {
            "ru": "✅ Я приду",
            "uz": "✅ Men qatnashaman",
            "en": "✅ I'll attend",
        }[lang]
        try:
            await context.bot.send_message(
                chat_id=int(user_key),
                text=MEETING_TEXTS[lang],
                reply_markup=keyboard([[InlineKeyboardButton(label, callback_data="rsvp_yes")]]),
            )
            sent += 1
        except Exception as exc:
            print(f"Не удалось отправить объявление пользователю {user_key}: {exc}")
            failed += 1
    await update.message.reply_text(
        f"Объявление отправлено: {sent}. Не удалось отправить: {failed}."
    )

async def paid_request_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_key = str(query.from_user.id)
    data = load_data()
    if user_key not in data:
        await query.answer("Сначала запусти бота через /start.", show_alert=True)
        return

    data[user_key]["payment_claimed"] = True
    save_data(data)
    person = data[user_key]
    name = query.from_user.full_name or "Без имени"
    username = f" (@{query.from_user.username})" if query.from_user.username else ""
    for admin_id in ADMIN_IDS:
        try:
            await context.bot.send_message(
                chat_id=admin_id,
                text=(
                    "🔔 Участник сообщил об оплате.\n"
                    f"Имя: {name}{username}\n"
                    f"Telegram ID: {user_key}\n"
                    "Проверь поступление денег. Для подтверждения отправь:\n"
                    f"/paid {user_key}"
                ),
            )
        except Exception as exc:
            print(f"Не удалось уведомить администратора {admin_id}: {exc}")

    lang = person.get("language", "ru")
    messages = {
        "ru": "Спасибо! Я сообщила организатору. Оплата будет подтверждена после проверки поступления денег.",
        "uz": "Rahmat! Tashkilotchiga xabar berdik. To‘lov pul kelib tushgani tekshirilgach tasdiqlanadi.",
        "en": "Thank you! The organizer has been notified. Payment will be confirmed after the transfer is checked.",
    }
    await query.edit_message_reply_markup(reply_markup=None)
    await context.bot.send_message(chat_id=int(user_key), text=messages.get(lang, messages["ru"]))

async def paid(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Admin confirms payment: /paid TELEGRAM_ID"""
    if update.effective_user.id not in ADMIN_IDS:
        await update.message.reply_text("Эта команда доступна только организатору.")
        return
    if not context.args or not context.args[0].isdigit():
        await update.message.reply_text("Формат: /paid Telegram_ID")
        return

    user_key = context.args[0]
    data = load_data()
    if user_key not in data:
        await update.message.reply_text("Участник с таким ID не найден.")
        return

    data[user_key]["paid"] = True
    save_data(data)
    lang = data[user_key].get("language", "ru")
    confirmation = {
        "ru": "✅ Оплата подтверждена! До встречи в «Разборе» 🤎",
        "uz": "✅ To‘lov tasdiqlandi! «Разбор» uchrashuvida ko‘rishguncha 🤎",
        "en": "✅ Payment confirmed! See you at Razbor 🤎",
    }
    try:
        await context.bot.send_message(
            chat_id=int(user_key),
            text=confirmation.get(lang, confirmation["ru"]),
        )
        await update.message.reply_text("Оплата отмечена и участнику отправлено подтверждение.")
    except Exception as exc:
        await update.message.reply_text(
            f"Оплата отмечена, но уведомление не отправлено: {exc}"
        )


def main():
    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("stats", stats))
    app.add_handler(CommandHandler("broadcast", broadcast))
    app.add_handler(CommandHandler("meeting", meeting))
    app.add_handler(CommandHandler("paid", paid))
    app.add_handler(CallbackQueryHandler(rsvp_handler, pattern="^rsvp_yes$"))
    app.add_handler(CallbackQueryHandler(paid_request_handler, pattern="^paid_request$"))
    app.add_handler(CallbackQueryHandler(button_handler))

    print('Бот «Разбор» запущен!')
    app.run_polling()



if __name__ == "__main__":
    main()