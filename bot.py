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
        f"📅 Подтвердили участие: {sum(bool(p.get('meeting_rsvp')) for p in participants)}",
        f"💳 Оплату подтвердили: {sum(bool(p.get('paid')) for p in participants)}",
        f"🧾 Чеков ожидают проверки: {sum(p.get('receipt_status') == 'pending_review' for p in participants)}",
        "",
        "📚 Язык чтения:",
    ]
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
        "📚 Следующая встреча книжного клуба «Разбор»!\n\n"
        "Обсуждаем книгу Джорджа Оруэлла «Скотный двор».\n\n"
        "📅 Суббота, 7 ноября\n"
        "🕓 Начало в 16:00\n"
        "📍 Самарканд, Sogdiana-A, микрорайон 108\n"
        "💳 Участие — 50 000 сум.\n\n"
        "Подтверди своё участие кнопкой ниже."
    ),
    "uz": (
        "📚 «Razbor» kitob klubining navbatdagi uchrashuvi!\n\n"
        "Uchrashuv to‘liq o‘zbek tilida bo‘lib o‘tadi va o‘zbek tilida "
        "kitob o‘qib, muhokama qilishni istaganlar uchun mo‘ljallangan.\n\n"
        "📖 Jorj Oruell — «Molxona»\n"
        "📅 7-noyabr, shanba\n"
        "🕑 Boshlanishi: 14:00\n"
        "📍 Samarqand, Sogdiana-A, 108-mikrorayon\n"
        "💳 Ishtirok narxi: 50 000 so‘m.\n\n"
        "Ishtirokingizni tasdiqlash uchun quyidagi tugmani bosing."
    ),
    "en": (
        "📚 The next Razbor Book Club meeting!\n\n"
        "We will discuss George Orwell’s Animal Farm.\n\n"
        "📅 Saturday, 7 November\n"
        "🕓 Starts at 16:00\n"
        "📍 Samarkand, Sogdiana-A, microdistrict 108\n"
        "💳 Participation fee: 50,000 UZS.\n\n"
        "Confirm your attendance using the button below."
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
        reading = (person.get("reading_language") or "").lower()
        if reading in ("узбекский", "o‘zbek tili", "uzbek", "uzbek tili"):
            lang = "uz"
        elif reading in ("английский", "ingliz tili", "english"):
            lang = "en"
        else:
            lang = "ru"
        label = {
            "ru": "✅ Подтвердить участие",
            "uz": "✅ Ishtirok etishni tasdiqlash",
            "en": "✅ Confirm attendance",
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
    app.add_handler(CallbackQueryHandler(rsvp_handler, pattern="^rsvp_yes$"))
    app.add_handler(CallbackQueryHandler(paid_request_handler, pattern="^paid_request$"))
    app.add_handler(CallbackQueryHandler(receipt_review_handler, pattern="^receipt_(approve|reject):"))
    app.add_handler(MessageHandler(filters.PHOTO, receipt_photo_handler))
    app.add_handler(CallbackQueryHandler(button_handler))

    print('Бот «Разбор» запущен!')
    app.run_polling()



if __name__ == "__main__":
    main()