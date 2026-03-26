import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton

TOKEN = "8734559104:AAFOMkO_rJEibsKnlD0pFTVNqNGxozZd_lc"
bot = telebot.TeleBot(TOKEN)

# ====== إعدادات (تتغير من داخل البوت) ======
ADMIN_ID = 7481039233  # ايديك
force_channel = None
welcome_text = "👋 أهلاً بك في بوت الهمسات!"

# ====== تخزين مؤقت ======
whispers = {}

# ====== دالة التحقق من الاشتراك ======
def check_sub(user_id):
    global force_channel
    if not force_channel:
        return True
    try:
        member = bot.get_chat_member(force_channel, user_id)
        return member.status in ['member', 'administrator', 'creator']
    except:
        return False

# ====== /start ======
@bot.message_handler(commands=['start'])
def start(msg):
    user_id = msg.from_user.id

    # اشتراك إجباري
    if not check_sub(user_id):
        markup = InlineKeyboardMarkup()
        markup.add(InlineKeyboardButton("📢 اشترك بالقناة", url=f"https://t.me/{force_channel.replace('@','')}"))
        markup.add(InlineKeyboardButton("✅ تحقق", callback_data="check_sub"))
        bot.send_message(user_id, "🚫 يجب الاشتراك بالقناة أولاً", reply_markup=markup)
        return

    args = msg.text.split()

    # فتح همسة
    if len(args) > 1:
        code = args[1]
        if code in whispers:
            sender, text = whispers[code]
            bot.send_message(user_id, f"💌 لديك همسة:\n\n{text}")
        else:
            bot.send_message(user_id, "❌ الهمسة غير موجودة")
        return

    # ترحيب
    bot.send_message(user_id, welcome_text)

# ====== إنشاء همسة ======
@bot.message_handler(func=lambda m: True)
def whisper(msg):
    user_id = msg.from_user.id

    if not check_sub(user_id):
        bot.send_message(user_id, "🚫 اشترك بالقناة أولاً")
        return

    code = str(len(whispers) + 1)
    whispers[code] = (user_id, msg.text)

    link = f"https://t.me/{bot.get_me().username}?start={code}"

    markup = InlineKeyboardMarkup()
    markup.add(InlineKeyboardButton("📨 إرسال الهمسة", url=f"https://t.me/share/url?url={link}"))

    bot.send_message(user_id, f"✅ تم إنشاء الهمسة:\n{link}", reply_markup=markup)

# ====== لوحة التحكم ======
@bot.message_handler(commands=['admin'])
def admin_panel(msg):
    if msg.from_user.id != ADMIN_ID:
        return

    markup = InlineKeyboardMarkup()
    markup.add(InlineKeyboardButton("📢 تعيين قناة", callback_data="set_channel"))
    markup.add(InlineKeyboardButton("📝 تغيير الترحيب", callback_data="set_welcome"))

    bot.send_message(msg.chat.id, "⚙️ لوحة التحكم", reply_markup=markup)

# ====== callbacks ======
@bot.callback_query_handler(func=lambda call: True)
def callbacks(call):
    global force_channel, welcome_text

    if call.data == "check_sub":
        if check_sub(call.from_user.id):
            bot.answer_callback_query(call.id, "✅ تم التحقق")
            bot.send_message(call.from_user.id, welcome_text)
        else:
            bot.answer_callback_query(call.id, "❌ لم تشترك بعد")

    elif call.data == "set_channel" and call.from_user.id == ADMIN_ID:
        msg = bot.send_message(call.message.chat.id, "✏️ أرسل معرف القناة (@channel)")
        bot.register_next_step_handler(msg, save_channel)

    elif call.data == "set_welcome" and call.from_user.id == ADMIN_ID:
        msg = bot.send_message(call.message.chat.id, "✏️ أرسل رسالة الترحيب الجديدة")
        bot.register_next_step_handler(msg, save_welcome)

def save_channel(msg):
    global force_channel
    force_channel = msg.text
    bot.send_message(msg.chat.id, f"✅ تم تعيين القناة: {force_channel}")

def save_welcome(msg):
    global welcome_text
    welcome_text = msg.text
    bot.send_message(msg.chat.id, "✅ تم تحديث رسالة الترحيب")

# ====== تشغيل ======
bot.infinity_polling()
