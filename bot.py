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
    MessageHandler,
    ContextTypes,
    filters,
)

TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
DATA_FILE = "participants.json"

# Реквизиты для оплаты участия во встрече
PAYMENT_CARD = "9860080164026348"
PAYMENT_RECIPIENT = "Гузаль Ачилова"
SINGLE_VISIT_FEE = "70 000 сум"
MONTHLY_PASS_FEE = "180 000 сум"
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
        "done": (
            "📚 Спасибо за ответы!\n\n"
            "Язык чтения сохранён! ❤️\n\n"
            "Следи за новостями «Разбора» — скоро увидимся на встрече!"
        ),
        "choose": "Выбери вариант:",
        "saved": "Ответ сохранён!",
        "menu": "Что хочешь сделать?",
        "edit": "✏️ Изменить ответы",
        "channel": "📢 Telegram-канал",
        "reading_done": "Язык чтения",
        "finish": "✅ Подтвердить выбор",
        "back": "⬅️ Назад",
        "saved_again": "Твои ответы обновлены!",
        "select_one": "Пожалуйста, выбери хотя бы один вариант.",
        "admin": "Эта команда доступна только организатору.",
        "stats": "📊 Участников в анкете: {count}",
        "rsvp_button": "✅ Подтвердить участие",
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
        "done": (
            "📚 Javoblaringiz uchun rahmat!\n\n"
            "Kitob o‘qish tilingiz saqlandi! ❤️\n\n"
            "«Razbor» yangiliklarini kuzatib boring — uchrashuvda ko‘rishamiz!"
        ),
        "choose": "Variantni tanlang:",
        "saved": "Javob saqlandi!",
        "menu": "Nima qilmoqchisiz?",
        "edit": "✏️ Javoblarni o‘zgartirish",
        "channel": "📢 Telegram kanal",
        "reading_done": "O‘qish tili",
        "finish": "✅ Tanlovni tasdiqlash",
        "back": "⬅️ Orqaga",
        "saved_again": "Javoblaringiz yangilandi!",
        "select_one": "Kamida bitta variantni tanlang.",
        "admin": "Bu buyruq faqat tashkilotchi uchun.",
        "stats": "📊 Anketani to‘ldirganlar: {count}",
        "rsvp_button": "✅ Ishtirok etishni tasdiqlash",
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
        "done": (
            "📚 Thank you for your answers!\n\n"
            "Your reading language has been saved! ❤️\n\n"
            "Follow Razbor updates — see you at a meeting!"
        ),
        "choose": "Choose an option:",
        "saved": "Your answer has been saved!",
        "menu": "What would you like to do?",
        "edit": "✏️ Edit answers",
        "channel": "📢 Telegram channel",
        "reading_done": "Reading language",
        "finish": "✅ Confirm selection",
        "back": "⬅️ Back",
        "saved_again": "Your answers have been updated!",
        "select_one": "Please select at least one option.",
        "admin": "This command is available only to the organizer.",
        "stats": "📊 Completed questionnaires: {count}",
        "rsvp_button": "✅ Confirm attendance",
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
    person = get_user_data(user.id)
    lang = person.get("language", "ru")
    if lang not in TEXTS:
        lang = "ru"
    if person.get("completed"):
        greetings = {
            "ru": "С возвращением в «Разбор»! 🤎\nТвои ответы уже сохранены. Следи за объявлениями о встречах.",
            "uz": "«Razbor»ga qaytganingizdan xursandmiz! 🤎\nJavoblaringiz saqlangan. Uchrashuvlar haqidagi xabarlarni kuzatib boring.",
            "en": "Welcome back to Razbor! 🤎\nYour answers are already saved. Stay tuned for meeting announcements.",
        }
        await update.message.reply_text(greetings[lang])
        return
    await update.message.reply_text(TEXTS["ru"]["welcome"], reply_markup=language_keyboard())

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

    if action == "edit":
        user["completed"] = False
        save_data(data)
        await show_reading_language(query, user_id)
        return

    if action.startswith("read_"):
        idx = int(action.split("_")[1])
        user["reading_language"] = READING_LANGS[lang][idx]
        user["completed"] = True
        save_data(data)
        await show_menu(query, user_id)
        return


async def stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if user_id not in ADMIN_IDS:
        await update.message.reply_text("Эта команда доступна только организатору.")
        return

    data = load_data()
    participants = [p for p in data.values() if p.get("completed")]
    languages = {}
    for person in participants:
        value = person.get("reading_language") or "Не выбрано"
        languages[value] = languages.get(value, 0) + 1

    lines = [
        "📊 СТАТИСТИКА «РАЗБОРА»",
        f"👥 Заполнили анкету: {len(participants)}",
        f"📖 Уже начали читать: {sum(p.get('reading_started') is True for p in participants)}",
        f"📖 Ещё не начали: {sum(p.get('reading_started') is False for p in participants)}",
        f"🙋 Придут на встречу: {sum(p.get('meeting_rsvp') is True for p in participants)}",
        f"🙅 Не придут: {sum(p.get('meeting_rsvp') is False for p in participants)}",
        "",
        "🌐 Язык бота:",
    ]
    bot_languages = {}
    for person in participants:
        value = person.get("language", "ru")
        bot_languages[value] = bot_languages.get(value, 0) + 1
    lines.extend(f"• {LANGUAGES.get(language, language)} — {count}" for language, count in bot_languages.items())
    lines += ["", "📚 Язык чтения:"]
    lines.extend(f"• {language} — {count}" for language, count in languages.items())
    await update.message.reply_text("\n".join(lines))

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
        [InlineKeyboardButton("✅ Подтвердить участие / Ishtirok etishni tasdiqlash", callback_data="rsvp_yes")]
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
    """After the participant confirms attendance, ask them to choose a payment format."""
    query = update.callback_query
    await query.answer()

    data = load_data()
    user_key = str(query.from_user.id)
    if user_key not in data or not data[user_key].get("completed"):
        await query.answer("Сначала запусти бота через /start и заполни анкету.", show_alert=True)
        return

    data[user_key]["meeting_rsvp"] = True
    save_data(data)
    lang = data[user_key].get("language", "ru")
    if lang not in TEXTS:
        lang = "ru"

    prompts = {
        "ru": "Отлично! 🤎 Теперь выбери удобный формат участия:",
        "uz": "Ajoyib! 🤎 Endi ishtirok turini tanlang:",
        "en": "Great! 🤎 Now choose your participation option:",
    }
    labels = {
        "ru": [("🎟 Разовое посещение — 70 000 сум", "choose_single"),
               ("📚 Месячный абонемент — 180 000 сум", "choose_monthly")],
        "uz": [("🎟 Bir martalik tashrif — 70 000 so‘m", "choose_single"),
               ("📚 Oylik abonement — 180 000 so‘m", "choose_monthly")],
        "en": [("🎟 Single visit — 70,000 UZS", "choose_single"),
               ("📚 Monthly pass — 180,000 UZS", "choose_monthly")],
    }
    await query.edit_message_text(
        prompts[lang],
        reply_markup=keyboard([[InlineKeyboardButton(label, callback_data=action)] for label, action in labels[lang]])
    )


async def choose_format_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Save the chosen plan and show the corresponding payment details."""
    query = update.callback_query
    await query.answer()
    user_key = str(query.from_user.id)
    data = load_data()
    if user_key not in data:
        await query.answer("Сначала запусти бота через /start.", show_alert=True)
        return

    lang = data[user_key].get("language", "ru")
    if lang not in PAYMENT_TEXTS:
        lang = "ru"

    if query.data == "choose_single":
        plan = "single"
        amount = SINGLE_VISIT_FEE
    else:
        plan = "monthly"
        amount = MONTHLY_PASS_FEE

    data[user_key]["participation_plan"] = plan
    data[user_key]["amount_due"] = amount
    data[user_key]["paid"] = False
    data[user_key]["payment_claimed"] = False
    data[user_key]["receipt_status"] = None
    save_data(data)

    await query.edit_message_text(
        PAYMENT_TEXTS[lang][plan],
        reply_markup=keyboard([[InlineKeyboardButton({
            "ru": "💸 Я оплатил(а)",
            "uz": "💸 To‘lov qildim",
            "en": "💸 I've paid",
        }[lang], callback_data="paid_request")]])
    )


MEETING_TEXTS = {
    "ru": (
        "📚 Встречаемся в книжном клубе «Разбор»!\n\n"
        "📅 28 ноября, суббота\n"
        "🕓 Начало в 16:00\n"
        "📍 Самарканд, Согдиана-А, 108-й микрорайон\n"
        "Ориентир: учебный центр Advanced.\n\n"
        "Выбери формат участия после подтверждения: разовое посещение или месячный абонемент.\n"
        "Нажми кнопку ниже, чтобы подтвердить, что планируешь прийти. 🤎"
    ),
    "uz": (
        "📚 «Разбор» kitob klubida uchrashamiz!\n\n"
        "📅 28-noyabr, shanba\n"
        "🕓 Boshlanishi: 16:00\n"
        "📍 Samarqand, Sogdiana-A, 108-mikrorayon\n"
        "Mo‘ljal: Advanced o‘quv markazi.\n\n"
        "Tasdiqlaganingizdan so‘ng bir martalik tashrif yoki oylik abonementni tanlashingiz mumkin.\n"
        "Kelishingizni tasdiqlash uchun quyidagi tugmani bosing. 🤎"
    ),
    "en": (
        "📚 Join the next Razbor Book Club meeting!\n\n"
        "📅 Saturday, November 28\n"
        "🕓 Starts at 16:00\n"
        "📍 Samarkand, Sogdiana-A, microdistrict 108\n"
        "Landmark: Advanced Learning Center.\n\n"
        "After confirming, choose a single visit or a monthly pass.\n"
        "Tap the button below to confirm your attendance. 🤎"
    ),
}

PAYMENT_TEXTS = {
    "ru": {
        "single": (
            "💳 Разовое посещение «Разбора»\n\n"
            f"Стоимость: {SINGLE_VISIT_FEE}\n"
            "Банк: HUMO\n"
            f"Получатель: {PAYMENT_RECIPIENT}\n"
            f"Номер карты: {PAYMENT_CARD}\n\n"
            "После перевода нажми «Я оплатил(а)» и отправь чек. Мы проверим оплату вручную."
        ),
        "monthly": (
            "📚 Месячный абонемент «Разбора»\n\n"
            f"Стоимость: {MONTHLY_PASS_FEE}\n"
            "Абонемент включает 4 встречи в течение месяца — независимо от того, сколько разных книг мы будем обсуждать.\n\n"
            "Если не получается прийти на встречу, её можно перенести на другую встречу этого месяца, если предупредить нас заранее. Твоё участие и деньги не сгорают.\n\n"
            "Банк: HUMO\n"
            f"Получатель: {PAYMENT_RECIPIENT}\n"
            f"Номер карты: {PAYMENT_CARD}\n\n"
            "После перевода нажми «Я оплатил(а)» и отправь чек. Мы проверим оплату вручную."
        ),
    },
    "uz": {
        "single": (
            "💳 «Разбор» klubiga bir martalik tashrif\n\n"
            f"Narxi: {SINGLE_VISIT_FEE}\n"
            "Karta turi: HUMO\n"
            f"Qabul qiluvchi: {PAYMENT_RECIPIENT}\n"
            f"Karta raqami: {PAYMENT_CARD}\n\n"
            "To‘lovdan so‘ng «To‘lov qildim» tugmasini bosing va chekni yuboring. To‘lovni qo‘lda tekshiramiz."
        ),
        "monthly": (
            "📚 «Разбор» oylik abonementi\n\n"
            f"Narxi: {MONTHLY_PASS_FEE}\n"
            "Abonement bir oy davomida 4 ta uchrashuvni o‘z ichiga oladi — muhokama qilinadigan kitoblar sonidan qat’i nazar.\n\n"
            "Agar uchrashuvga kela olmasangiz, oldindan ogohlantirgan holda uni shu oy ichidagi boshqa uchrashuvga ko‘chirishingiz mumkin. Ishtirokingiz va pulingiz kuyib ketmaydi.\n\n"
            "Karta turi: HUMO\n"
            f"Qabul qiluvchi: {PAYMENT_RECIPIENT}\n"
            f"Karta raqami: {PAYMENT_CARD}\n\n"
            "To‘lovdan so‘ng «To‘lov qildim» tugmasini bosing va chekni yuboring. To‘lovni qo‘lda tekshiramiz."
        ),
    },
    "en": {
        "single": (
            "💳 Razbor single visit\n\n"
            f"Price: {SINGLE_VISIT_FEE}\n"
            "Bank: HUMO\n"
            f"Recipient: {PAYMENT_RECIPIENT}\n"
            f"Card number: {PAYMENT_CARD}\n\n"
            "After transferring the payment, tap “I've paid” and send the receipt. We will verify it manually."
        ),
        "monthly": (
            "📚 Razbor monthly pass\n\n"
            f"Price: {MONTHLY_PASS_FEE}\n"
            "The pass includes 4 meetings during the month, regardless of how many different books are discussed.\n\n"
            "If you cannot attend a meeting, you may move it to another meeting in the same month by notifying us in advance. Your payment and place will not be forfeited.\n\n"
            "Bank: HUMO\n"
            f"Recipient: {PAYMENT_RECIPIENT}\n"
            f"Card number: {PAYMENT_CARD}\n\n"
            "After transferring the payment, tap “I've paid” and send the receipt. We will verify it manually."
        ),
    },
}

MEETING_ANNOUNCEMENT = {
    "ru": (
        "🤎 Напоминаем: сегодня встречаемся в книжном клубе «Разбор»!\\n\\n"
        "📖 Обсуждаем роман Ф. М. Достоевского «Униженные и оскорблённые».\\n"
        "🕓 Начало в 16:00.\\n"
        "📍 Самарканд, Согдиана-А, 108-й микрорайон, ориентир — учебный центр Advanced.\\n\\n"
        "Пожалуйста, подтверди, получится ли у тебя сегодня прийти?"
    ),
    "uz": (
        "🤎 Eslatib o‘tamiz: bugun «Разбор» kitob klubida uchrashamiz!\\n\\n"
        "📖 F. M. Dostoyevskiyning «Xo‘rlanganlar va haqoratlanganlar» romanini muhokama qilamiz.\\n"
        "🕓 Boshlanishi: 16:00.\\n"
        "📍 Samarqand, Sogdiana-A, 108-mikrorayon, mo‘ljal — Advanced o‘quv markazi.\\n\\n"
        "Iltimos, bugun kela olishingizni tasdiqlang."
    ),
    "en": (
        "🤎 A reminder: our Razbor Book Club meeting is today!\\n\\n"
        "📖 We’ll discuss Fyodor Dostoevsky’s *The Insulted and Injured*.\\n"
        "🕓 We start at 16:00.\\n"
        "📍 Samarkand, Sogdiana-A, microdistrict 108, near the Advanced Learning Center.\\n\\n"
        "Please confirm whether you’ll be able to join us today."
    ),
}

READING_QUESTION_BUTTONS = {
    "ru": [("📖 Да, уже читаю", "reading_yes"), ("⏳ Ещё нет", "reading_no")],
    "uz": [("📖 Ha, o‘qishni boshladim", "reading_yes"), ("⏳ Hali yo‘q", "reading_no")],
    "en": [("📖 Yes, I’ve started", "reading_yes"), ("⏳ Not yet", "reading_no")],
}

ATTENDANCE_QUESTIONS = {
    "ru": "Спасибо за ответ! 🤎\n\nПланируешь прийти на встречу 5 декабря в 16:00?",
    "uz": "Javobingiz uchun rahmat! 🤎\n\n5-dekabr kuni soat 16:00 dagi uchrashuvga kelasizmi?",
    "en": "Thanks for letting us know! 🤎\n\nAre you planning to join us on December 5 at 16:00?",
}
ATTENDANCE_BUTTONS = {
    "ru": [("✅ Да, буду", "attendance_yes"), ("❌ Не получится", "attendance_no")],
    "uz": [("✅ Ha, kelaman", "attendance_yes"), ("❌ Afsuski, yo‘q", "attendance_no")],
    "en": [("✅ Yes, I’ll be there", "attendance_yes"), ("❌ I can’t make it", "attendance_no")],
}
FINAL_ANSWERS = {
    "ru": {
        "yes": "Отлично, будем ждать тебя! 🤎\nДо встречи в «Разборе»!",
        "no": "Спасибо, что ответил(а)! 🤎 Будем рады видеть тебя на следующих встречах «Разбора».",
    },
    "uz": {
        "yes": "Ajoyib, sizni kutamiz! 🤎\n«Разбор» uchrashuvida ko‘rishguncha!",
        "no": "Javob berganingiz uchun rahmat! 🤎 Sizni «Разбор»ning keyingi uchrashuvlarida kutamiz.",
    },
    "en": {
        "yes": "Wonderful, we’ll be expecting you! 🤎\nSee you at Razbor!",
        "no": "Thanks for letting us know! 🤎 We’d love to see you at a future Razbor meeting.",
    },
}

async def meeting(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Admin command: send today's meeting reminder and collect attendance in each user's language."""
    if update.effective_user.id not in ADMIN_IDS:
        await update.message.reply_text("Эта команда доступна только организатору.")
        return

    data = load_data()
    sent = failed = 0
    for user_key, person in data.items():
        if not person.get("completed"):
            continue
        lang = person.get("language", "ru")
        if lang not in MEETING_ANNOUNCEMENT:
            lang = "ru"
        try:
            await context.bot.send_message(
                chat_id=int(user_key),
                text=MEETING_ANNOUNCEMENT[lang],
                reply_markup=keyboard([
                    [InlineKeyboardButton(label, callback_data=callback)]
                    for label, callback in ATTENDANCE_BUTTONS[lang]
                ]),
            )
            sent += 1
        except Exception as exc:
            print(f"Не удалось отправить напоминание пользователю {user_key}: {exc}")
            failed += 1

    await update.message.reply_text(
        f"Напоминание отправлено: {sent}. Не удалось отправить: {failed}."
    )

async def reading_progress_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Save whether the participant has started the book and ask about attendance."""
    query = update.callback_query
    user_key = str(query.from_user.id)
    data = load_data()
    if user_key not in data or not data[user_key].get("completed"):
        await query.answer("Сначала запусти бота через /start.", show_alert=True)
        return
    await query.answer()

    data[user_key]["reading_started"] = query.data == "reading_yes"
    save_data(data)
    lang = data[user_key].get("language", "ru")
    if lang not in ATTENDANCE_QUESTIONS:
        lang = "ru"
    await query.edit_message_text(
        ATTENDANCE_QUESTIONS[lang],
        reply_markup=keyboard([
            [InlineKeyboardButton(label, callback_data=callback)]
            for label, callback in ATTENDANCE_BUTTONS[lang]
        ]),
    )


async def attendance_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Save attendance; if yes, continue to the existing payment-plan selection."""
    query = update.callback_query
    user_key = str(query.from_user.id)
    data = load_data()
    if user_key not in data or not data[user_key].get("completed"):
        await query.answer("Сначала запусти бота через /start.", show_alert=True)
        return
    await query.answer()

    will_attend = query.data == "attendance_yes"
    data[user_key]["meeting_rsvp"] = will_attend
    data[user_key]["meeting_rsvp_at"] = query.message.date.isoformat() if query.message and query.message.date else None
    save_data(data)

    lang = data[user_key].get("language", "ru")
    if lang not in FINAL_ANSWERS:
        lang = "ru"

    if not will_attend:
        await query.edit_message_text(FINAL_ANSWERS[lang]["no"])
        return

    prompts = {
        "ru": "Отлично! 🤎 Выбери формат участия:",
        "uz": "Ajoyib! 🤎 Ishtirok turini tanlang:",
        "en": "Wonderful! 🤎 Choose your participation option:",
    }
    labels = {
        "ru": [("🎟 Разовое посещение — 70 000 сум", "choose_single"),
               ("📚 Месячный абонемент — 180 000 сум", "choose_monthly")],
        "uz": [("🎟 Bir martalik tashrif — 70 000 so‘m", "choose_single"),
               ("📚 Oylik abonement — 180 000 so‘m", "choose_monthly")],
        "en": [("🎟 Single visit — 70,000 UZS", "choose_single"),
               ("📚 Monthly pass — 180,000 UZS", "choose_monthly")],
    }
    await query.edit_message_text(
        prompts[lang],
        reply_markup=keyboard([
            [InlineKeyboardButton(label, callback_data=callback)]
            for label, callback in labels[lang]
        ]),
    )

async def paid_request_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Ask the participant to upload a payment receipt photo."""
    query = update.callback_query
    await query.answer()
    user_key = str(query.from_user.id)
    data = load_data()

    if user_key not in data:
        await query.answer("Сначала запусти бота через /start.", show_alert=True)
        return

    data[user_key]["payment_claimed"] = True
    data[user_key]["receipt_status"] = "awaiting_receipt"
    save_data(data)
    context.user_data["awaiting_receipt"] = True

    lang = data[user_key].get("language", "ru")
    prompts = {
        "ru": "📷 Теперь отправь сюда скриншот или фото чека об оплате.\n\n"
              "После получения чека мы проверим перевод и сообщим результат.",
        "uz": "📷 Endi to‘lov chekini yoki skrinshotini shu yerga yuboring.\n\n"
              "Chekni olgach, to‘lovni tekshirib, natijani xabar qilamiz.",
        "en": "📷 Please send a screenshot or photo of your payment receipt here.\n\n"
              "We will check the transfer and let you know.",
    }
    await query.edit_message_reply_markup(reply_markup=None)
    await context.bot.send_message(
        chat_id=query.from_user.id,
        text=prompts.get(lang, prompts["ru"]),
    )


async def receipt_photo_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Forward receipt photos to the organizer with participant identity and review buttons."""
    user = update.effective_user
    user_key = str(user.id)

    data = load_data()
    awaiting = context.user_data.get("awaiting_receipt") or data.get(user_key, {}).get("receipt_status") == "awaiting_receipt"
    if not awaiting:
        await update.message.reply_text(
            "Чтобы отправить чек, сначала нажми «Я оплатил(а)» в сообщении с реквизитами."
        )
        return

    if user_key not in data:
        await update.message.reply_text("Сначала запусти бота через /start.")
        return

    photo = update.message.photo[-1]
    data[user_key]["receipt_file_id"] = photo.file_id
    data[user_key]["receipt_status"] = "pending_review"
    data[user_key]["receipt_submitted_at"] = update.message.date.isoformat()
    save_data(data)
    context.user_data["awaiting_receipt"] = False

    name = user.full_name or "Без имени"
    username = f" (@{user.username})" if user.username else ""
    review_keyboard = keyboard([
        [
            InlineKeyboardButton("✅ Подтвердить оплату", callback_data=f"receipt_approve:{user_key}"),
            InlineKeyboardButton("❌ Отклонить", callback_data=f"receipt_reject:{user_key}"),
        ]
    ])

    delivered = False
    for admin_id in ADMIN_IDS:
        try:
            await context.bot.send_photo(
                chat_id=admin_id,
                photo=photo.file_id,
                caption=(
                    "🧾 Новый чек на проверку\n"
                    f"Участник: {name}{username}\n"
                    f"Telegram ID: {user_key}\n"
                    "Проверь поступление денег в банковском приложении."
                ),
                reply_markup=review_keyboard,
            )
            delivered = True
        except Exception as exc:
            print(f"Не удалось отправить чек администратору {admin_id}: {exc}")

    lang = data[user_key].get("language", "ru")
    if delivered:
        messages = {
            "ru": "Спасибо! Чек отправлен организатору. Оплата будет подтверждена после проверки поступления денег.",
            "uz": "Rahmat! Chek tashkilotchiga yuborildi. To‘lov pul kelib tushgani tekshirilgach tasdiqlanadi.",
            "en": "Thank you! Your receipt was sent to the organizer. Payment will be confirmed after the transfer is checked.",
        }
    else:
        messages = {
            "ru": "Чек сохранён, но уведомление организатору не удалось отправить. Попробуй позже.",
            "uz": "Chek saqlandi, ammo tashkilotchiga xabar yuborilmadi. Keyinroq urinib ko‘ring.",
            "en": "Your receipt was saved, but the organizer could not be notified. Please try again later.",
        }
    await update.message.reply_text(messages.get(lang, messages["ru"]))


async def receipt_review_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Organizer approves or rejects a submitted receipt."""
    query = update.callback_query
    await query.answer()

    if query.from_user.id not in ADMIN_IDS:
        await query.answer("Только организатор может проверять чеки.", show_alert=True)
        return

    action, user_key = query.data.split(":", 1)
    data = load_data()
    if user_key not in data:
        await query.edit_message_caption(
            caption=(query.message.caption or "") + "\n\n⚠️ Участник не найден."
        )
        return

    lang = data[user_key].get("language", "ru")
    if action == "receipt_approve":
        data[user_key]["paid"] = True
        data[user_key]["receipt_status"] = "approved"
        confirmation = {
            "ru": "✅ Оплата подтверждена! До встречи в «Разборе» 🤎",
            "uz": "✅ To‘lov tasdiqlandi! «Разбор» uchrashuvida ko‘rishguncha 🤎",
            "en": "✅ Payment confirmed! See you at Razbor 🤎",
        }
        result_text = "✅ ОПЛАТА ПОДТВЕРЖДЕНА"
    else:
        data[user_key]["paid"] = False
        data[user_key]["receipt_status"] = "rejected"
        confirmation = {
            "ru": "Чек пока не удалось подтвердить. Проверь, пожалуйста, перевод и отправь корректный чек или свяжись с организатором.",
            "uz": "Chekni hozircha tasdiqlab bo‘lmadi. Iltimos, o‘tkazmani tekshiring va to‘g‘ri chekni yuboring yoki tashkilotchi bilan bog‘laning.",
            "en": "We couldn't confirm this receipt. Please check your transfer and send the correct receipt, or contact the organizer.",
        }
        result_text = "❌ ЧЕК ОТКЛОНЁН — ОЖИДАЕТСЯ УТОЧНЕНИЕ"

    save_data(data)
    try:
        await context.bot.send_message(
            chat_id=int(user_key),
            text=confirmation.get(lang, confirmation["ru"]),
        )
    except Exception as exc:
        print(f"Не удалось уведомить участника {user_key}: {exc}")

    await query.edit_message_caption(
        caption=(query.message.caption or "") + f"\n\n{result_text}",
        reply_markup=None,
    )




def main():
    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("stats", stats))
    app.add_handler(CommandHandler("broadcast", broadcast))
    app.add_handler(CommandHandler("meeting", meeting))
    app.add_handler(CallbackQueryHandler(reading_progress_handler, pattern="^reading_(yes|no)$"))
    app.add_handler(CallbackQueryHandler(attendance_handler, pattern="^attendance_(yes|no)$"))
    app.add_handler(CallbackQueryHandler(rsvp_handler, pattern="^rsvp_yes$"))
    app.add_handler(CallbackQueryHandler(choose_format_handler, pattern="^choose_(single|monthly)$"))
    app.add_handler(CallbackQueryHandler(paid_request_handler, pattern="^paid_request$"))
    app.add_handler(CallbackQueryHandler(receipt_review_handler, pattern="^receipt_(approve|reject):"))
    app.add_handler(MessageHandler(filters.PHOTO, receipt_photo_handler))
    app.add_handler(CallbackQueryHandler(button_handler))

    print('Бот «Разбор» запущен!')
    app.run_polling()



if __name__ == "__main__":
    main()