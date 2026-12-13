import os, json, logging, asyncio
from pathlib import Path
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (Application, CommandHandler, CallbackQueryHandler,
    MessageHandler, ContextTypes, filters)

# Razbor Book Club — single main bot
TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
ADMIN_IDS = {5257228897}
DATA_FILE = Path(__file__).with_name('participants.json')
PAYMENT_CARD = '9860100126256138'
PAYMENT_RECIPIENT = 'Гузаль Ачилова'
BANK = 'HUMO'
SINGLE_FEE = '70 000 сум'
MONTHLY_FEE = '180 000 сум'

# Current Uzbek reminder. Change the text here for the next meeting.
MEETING_UZ = (
    '🤎 Eslatib o‘tamiz: bugun «Разбор» kitob klubida uchrashamiz!\n\n'
    '🕑 Boshlanishi: 14:00\n'
    '📍 Samarqand, Farhod ko‘chasi, 35-uy\n\n'
    'Iltimos, kelishingizni tasdiqlang.'
)

LANG_NAMES = {'ru': 'Русский', 'uz': 'O‘zbekcha', 'en': 'English'}
TEXT = {
 'ru': {'welcome':'📚 Добро пожаловать в «Разбор»!\nВыбери язык общения:',
        'reading':'На каком языке тебе комфортнее читать и обсуждать книги?',
        'done':'Спасибо! Твои ответы сохранены. 🤎',
        'back':'⬅️ Назад','start_again':'С возвращением! Твои ответы сохранены. 🤎',
        'receipt':'📷 Отправь фото или скриншот чека сюда.',
        'need_start':'Сначала запусти бота командой /start.',
        'admin':'Эта команда доступна только организатору.'},
 'uz': {'welcome':'📚 «Разбор» kitob klubiga xush kelibsiz!\nBot tilini tanlang:',
        'reading':'Kitoblarni qaysi tilda o‘qish va muhokama qilish sizga qulay?',
        'done':'Rahmat! Javoblaringiz saqlandi. 🤎',
        'back':'⬅️ Orqaga','start_again':'Qaytganingizdan xursandmiz! Javoblaringiz saqlangan. 🤎',
        'receipt':'📷 To‘lov chekini shu yerga yuboring.',
        'need_start':'Avval /start buyrug‘ini bosing.',
        'admin':'Bu buyruq faqat tashkilotchi uchun.'},
 'en': {'welcome':'📚 Welcome to Razbor Book Club!\nChoose your bot language:',
        'reading':'Which language would you prefer to read and discuss books in?',
        'done':'Thank you! Your answers have been saved. 🤎',
        'back':'⬅️ Back','start_again':'Welcome back! Your answers are saved. 🤎',
        'receipt':'📷 Please send your payment receipt photo here.',
        'need_start':'Please start the bot with /start first.',
        'admin':'This command is available only to the organizer.'}}
READING = {
 'ru':['Русский','Узбекский','Английский','Без разницы'],
 'uz':['Rus tili','O‘zbek tili','Ingliz tili','Farqi yo‘q'],
 'en':['Russian','Uzbek','English','No preference']}
ATTEND = {
 'ru': [('✅ Да, буду','attendance_yes'),('❌ Не получится','attendance_no')],
 'uz': [('✅ Ha, kelaman','attendance_yes'),('❌ Afsuski, yo‘q','attendance_no')],
 'en': [('✅ Yes, I’ll be there','attendance_yes'),('❌ I can’t make it','attendance_no')]}

logging.basicConfig(level=logging.INFO)
log = logging.getLogger('razbor')

def load_data():
    if not DATA_FILE.exists(): return {}
    try:
        with DATA_FILE.open(encoding='utf-8') as f: data=json.load(f)
        return data if isinstance(data, dict) else {}
    except (json.JSONDecodeError, OSError) as e:
        log.exception('Could not read participants.json: %s', e)
        raise RuntimeError('participants.json повреждён или недоступен; файл не перезаписывался.')

def save_data(data):
    tmp = DATA_FILE.with_suffix('.json.tmp')
    with tmp.open('w', encoding='utf-8') as f: json.dump(data,f,ensure_ascii=False,indent=2)
    tmp.replace(DATA_FILE)

def kb(rows): return InlineKeyboardMarkup(rows)
def is_admin(update): return update.effective_user and update.effective_user.id in ADMIN_IDS

def ensure_person(data, uid):
    key=str(uid)
    if key not in data:
        data[key]={'language':None,'reading_language':None,'completed':False,
                   'meeting_rsvp':None,'participation_plan':None,'paid':False,
                   'payment_claimed':False,'receipt_status':None}
    return data[key]

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    data=load_data(); p=ensure_person(data, update.effective_user.id); save_data(data)
    lang=p.get('language')
    if p.get('completed'):
        lang=lang if lang in TEXT else 'ru'
        await update.message.reply_text(TEXT[lang]['start_again'])
        return
    await update.message.reply_text(TEXT['ru']['welcome'], reply_markup=kb([
        [InlineKeyboardButton('🇷🇺 Русский',callback_data='lang_ru')],
        [InlineKeyboardButton('🇺🇿 O‘zbekcha',callback_data='lang_uz')],
        [InlineKeyboardButton('🇬🇧 English',callback_data='lang_en')]]))

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q=update.callback_query; await q.answer(); uid=str(q.from_user.id)
    data=load_data(); p=ensure_person(data,uid); a=q.data
    if a.startswith('lang_'):
        p['language']=a[-2:]; save_data(data); lang=p['language']
        await q.edit_message_text(TEXT[lang]['reading'],reply_markup=kb([
            [InlineKeyboardButton(v,callback_data=f'read_{i}')] for i,v in enumerate(READING[lang])]))
    elif a.startswith('read_'):
        lang=p.get('language') or 'ru'; i=int(a.split('_')[1])
        if i not in range(len(READING[lang])): return
        p['reading_language']=READING[lang][i]; p['completed']=True; save_data(data)
        await q.edit_message_text(TEXT[lang]['done'])
    elif a in ('attendance_yes','attendance_no'):
        if not p.get('completed'):
            await q.answer(TEXT.get(p.get('language') or 'ru',TEXT['ru'])['need_start'],show_alert=True); return
        yes=a.endswith('yes'); p['meeting_rsvp']=yes; save_data(data)
        lang=p.get('language') or 'ru'
        if not yes:
            msg={'ru':'Спасибо за ответ! Будем рады видеть тебя в следующий раз.','uz':'Javobingiz uchun rahmat! Keyingi uchrashuvlarda kutamiz.','en':'Thanks for letting us know. Hope to see you next time.'}
            await q.edit_message_text(msg[lang]); return
        opts={
          'ru':[('🎟 Разовое посещение — 70 000 сум','plan_single'),('📚 Месячный абонемент — 180 000 сум','plan_monthly')],
          'uz':[('🎟 Bir martalik tashrif — 70 000 so‘m','plan_single'),('📚 Oylik abonement — 180 000 so‘m','plan_monthly')],
          'en':[('🎟 Single visit — 70,000 UZS','plan_single'),('📚 Monthly pass — 180,000 UZS','plan_monthly')]}
        prompts={'ru':'Отлично! Выбери формат участия:','uz':'Ajoyib! Ishtirok turini tanlang:','en':'Great! Choose your participation option:'}
        await q.edit_message_text(prompts[lang],reply_markup=kb([[InlineKeyboardButton(t,callback_data=c)] for t,c in opts[lang]]))
    elif a in ('plan_single','plan_monthly'):
        plan='single' if a.endswith('single') else 'monthly'; p['participation_plan']=plan
        p['amount_due']=SINGLE_FEE if plan=='single' else MONTHLY_FEE
        p['paid']=False; p['payment_claimed']=False; p['receipt_status']=None; save_data(data)
        lang=p.get('language') or 'ru'; fee=p['amount_due']
        texts={
          'ru':f"💳 Оплата «Разбора»\nСумма: {fee}\nБанк: {BANK}\nПолучатель: {PAYMENT_RECIPIENT}\nКарта: {PAYMENT_CARD}\n\nПосле перевода нажми «Я оплатил(а)» и отправь чек.",
          'uz':f"💳 «Разбор» to‘lovi\nSumma: {fee}\nBank: {BANK}\nQabul qiluvchi: {PAYMENT_RECIPIENT}\nKarta: {PAYMENT_CARD}\n\nPul o‘tkazgach, «To‘lov qildim» tugmasini bosing va chekni yuboring.",
          'en':f"💳 Razbor payment\nAmount: {fee}\nBank: {BANK}\nRecipient: {PAYMENT_RECIPIENT}\nCard: {PAYMENT_CARD}\n\nAfter transferring, tap I've paid and send the receipt."}
        paid_label={'ru':'💸 Я оплатил(а)','uz':'💸 To‘lov qildim','en':"💸 I've paid"}[lang]
        await q.edit_message_text(texts[lang],reply_markup=kb([[InlineKeyboardButton(paid_label,callback_data='paid_request')]]))
    elif a=='paid_request':
        p['payment_claimed']=True; p['receipt_status']='awaiting_receipt'; save_data(data)
        context.user_data['awaiting_receipt']=True
        lang=p.get('language') or 'ru'; await q.edit_message_text(TEXT[lang]['receipt'])
    elif a.startswith('receipt_'):
        if not is_admin(update): await q.answer('Только организатор.',show_alert=True); return
        action, target=a.split(':',1); d=load_data()
        if target not in d: await q.edit_message_caption('Участник не найден.'); return
        ok=action=='receipt_approve'; d[target]['paid']=ok; d[target]['receipt_status']='approved' if ok else 'rejected'; save_data(d)
        lang=d[target].get('language') or 'ru'
        notes={'ru':('✅ Оплата подтверждена! До встречи в «Разборе» 🤎','Чек не подтверждён. Проверь перевод и отправь корректный чек.'),
               'uz':('✅ To‘lov tasdiqlandi! 🤎','Chek tasdiqlanmadi. Iltimos, to‘lovni tekshiring.'),
               'en':('✅ Payment confirmed! 🤎','Receipt not approved. Please check the transfer.')}
        try: await context.bot.send_message(int(target),notes[lang][0 if ok else 1])
        except Exception: log.exception('Could not notify participant %s',target)
        await q.edit_message_caption((q.message.caption or '')+'\n'+('✅ ОПЛАТА ПОДТВЕРЖДЕНА' if ok else '❌ ЧЕК ОТКЛОНЁН'),reply_markup=None)

async def receipt_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid=str(update.effective_user.id); data=load_data(); p=data.get(uid)
    if not p or p.get('receipt_status')!='awaiting_receipt':
        await update.message.reply_text('Сначала выбери оплату и нажми кнопку «Я оплатил(а)».'); return
    photo=update.message.photo[-1]; p['receipt_file_id']=photo.file_id; p['receipt_status']='pending_review'; save_data(data)
    name=update.effective_user.full_name; username=' @'+update.effective_user.username if update.effective_user.username else ''
    review=kb([[InlineKeyboardButton('✅ Подтвердить оплату',callback_data=f'receipt_approve:{uid}'),InlineKeyboardButton('❌ Отклонить',callback_data=f'receipt_reject:{uid}')]])
    delivered=False
    for admin in ADMIN_IDS:
        try:
            await context.bot.send_photo(admin,photo.file_id,caption=f'🧾 Новый чек\nУчастник: {name}{username}\nTelegram ID: {uid}\nТариф: {p.get("participation_plan")}\nСумма: {p.get("amount_due")}\nПроверь поступление в банковском приложении.',reply_markup=review); delivered=True
        except Exception: log.exception('Receipt forwarding failed')
    lang=p.get('language') or 'ru'
    msg={'ru':'Чек отправлен организатору на проверку.','uz':'Chek tekshirish uchun tashkilotchiga yuborildi.','en':'Receipt sent to the organizer for review.'}
    if not delivered: msg={'ru':'Чек сохранён, но организатору не удалось отправить уведомление.','uz':'Chek saqlandi, ammo tashkilotchiga xabar yuborilmadi.','en':'Receipt saved, but organizer could not be notified.'}
    await update.message.reply_text(msg[lang])

async def stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update): await update.message.reply_text(TEXT['ru']['admin']); return
    data=load_data(); people=[p for p in data.values() if isinstance(p,dict)]
    completed=[p for p in people if p.get('completed')]
    lines=['📊 СТАТИСТИКА «РАЗБОРА»',f'Всего пользователей: {len(people)}',f'Анкет завершено: {len(completed)}','', '🌐 Язык бота:']
    for l,n in LANG_NAMES.items(): lines.append(f'• {n}: {sum(p.get("language")==l for p in people)}')
    lines += ['', '📖 Язык чтения:']
    for val in sorted({str(p.get('reading_language')) for p in completed if p.get('reading_language')}): lines.append(f'• {val}: {sum(p.get("reading_language")==val for p in completed)}')
    lines += ['',f'🙋 Подтвердили участие: {sum(p.get("meeting_rsvp") is True for p in people)}',f'🙅 Отказались: {sum(p.get("meeting_rsvp") is False for p in people)}',f'💳 Чеков ожидают проверки: {sum(p.get("receipt_status")=="pending_review" for p in people)}',f'✅ Оплат подтверждено: {sum(p.get("paid") is True for p in people)}']
    await update.message.reply_text('\n'.join(lines))

async def poll_results(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await stats(update,context)

async def send_meetings(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update): await update.message.reply_text(TEXT['ru']['admin']); return
    data=load_data(); targets=[]
    for uid,p in data.items():
        if isinstance(p,dict) and p.get('completed') and p.get('language')=='uz': targets.append((uid,p))
    sent=[]; failed=[]
    for uid,p in targets:
        try:
            await context.bot.send_message(chat_id=int(uid),text=MEETING_UZ,reply_markup=kb([[InlineKeyboardButton('✅ Ha, kelaman',callback_data='attendance_yes'),InlineKeyboardButton('❌ Afsuski, yo‘q',callback_data='attendance_no')]]))
            sent.append((uid,p))
            await asyncio.sleep(0.04)
        except Exception as e:
            failed.append((uid,p,str(e))); log.exception('Meeting announcement failed for %s',uid)
    def label(uid,p):
        return (p.get('full_name') or p.get('name') or f'ID {uid}') + (f" (@{p['username']})" if p.get('username') else '')
    lines=['📨 РАССЫЛКА ДЛЯ УЗБЕКСКОЙ ГРУППЫ','',f'Всего подходящих участников: {len(targets)}',f'✅ Отправлено: {len(sent)}',f'❌ Ошибок: {len(failed)}','', 'Успешно отправлено:']
    lines += [f'• {label(uid,p)}' for uid,p in sent] or ['• Нет']
    lines += ['', 'Не удалось отправить:']
    lines += [f'• {label(uid,p)} — {err[:120]}' for uid,p,err in failed] or ['• Нет']
    report='\n'.join(lines)
    for i in range(0,len(report),3900): await update.message.reply_text(report[i:i+3900])

async def broadcast(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update): await update.message.reply_text(TEXT['ru']['admin']); return
    msg=' '.join(context.args).strip()
    if not msg: await update.message.reply_text('Использование: /broadcast текст сообщения'); return
    data=load_data(); sent=failed=0
    for uid,p in data.items():
        if not isinstance(p,dict) or not p.get('completed'): continue
        try: await context.bot.send_message(int(uid),msg); sent+=1
        except Exception: failed+=1; log.exception('Broadcast failed: %s',uid)
    await update.message.reply_text(f'Рассылка завершена. Отправлено: {sent}. Ошибок: {failed}.')

async def post_init(app):
    await app.bot.set_my_commands([
      ('start','Начать / открыть меню'),('stats','Статистика для организатора'),
      ('poll_results','Результаты / статистика'),('send_meetings','Повторная рассылка узбекской группе'),
      ('meeting','Повторная рассылка узбекской группе'),('broadcast','Объявление всем участникам')])

def main():
    if not TOKEN: raise RuntimeError('Set TELEGRAM_BOT_TOKEN in hosting environment variables.')
    app=Application.builder().token(TOKEN).post_init(post_init).build()
    app.add_handler(CommandHandler('start',start))
    app.add_handler(CommandHandler('stats',stats))
    app.add_handler(CommandHandler('poll_results',poll_results))
    app.add_handler(CommandHandler('send_meetings',send_meetings))
    app.add_handler(CommandHandler('meeting',send_meetings))
    app.add_handler(CommandHandler('broadcast',broadcast))
    app.add_handler(CallbackQueryHandler(button_handler))
    app.add_handler(MessageHandler(filters.PHOTO,receipt_photo))
    log.info('Razbor bot started')
    app.run_polling(drop_pending_updates=False)

if __name__=='__main__': main()
