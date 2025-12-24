import telebot
import random
from telebot import types
from io import BytesIO

# API TOKEN
API_TOKEN = '8338478408:AAEV3otptv8Udec344Pnj3n_57exdMy1KwU'
bot = telebot.TeleBot(API_TOKEN)

user_sessions = {}

def get_combined_markup():
    markup = types.InlineKeyboardMarkup(row_width=2)
    btn_restart = types.InlineKeyboardButton("🔄 RESTART", callback_data="restart_only")
    btn_clear = types.InlineKeyboardButton("🗑️ CLEAR CHAT", callback_data="clear_chat")
    markup.add(btn_restart, btn_clear)
    return markup

def get_variant_choice_markup():
    markup = types.InlineKeyboardMarkup(row_width=1)
    btn_user = types.InlineKeyboardButton("⭐ ONLY USERNAME ⭐", callback_data="path_username")
    btn_full = types.InlineKeyboardButton("🏆 FULL GMAIL 🏆", callback_data="path_full")
    markup.add(btn_user, btn_full)
    return markup

@bot.message_handler(commands=['start', 'help'])
def handle_start(message):
    welcome = (
        "<b>🎉 EMAIL VARIANT BOT ACTIVE 🤖</b>\n\n"
        "<b>💥 Created By @Lohit_69💎</b>\n\n"
        "<b>📥 SEND AN EMAIL ADDRESS:</b>"
    )
    sent_msg = bot.send_message(message.chat.id, welcome, parse_mode="HTML", reply_markup=get_combined_markup())
    user_sessions[message.chat.id] = {'msgs': [message.message_id, sent_msg.message_id]}

@bot.callback_query_handler(func=lambda call: True)
def handle_callbacks(call):
    chat_id = call.message.chat.id
    data = user_sessions.get(chat_id)

    if call.data == "restart_only":
        bot.send_message(chat_id, "<b>🔄 READY! Send email.</b>", parse_mode="HTML", reply_markup=get_combined_markup())

    elif call.data == "clear_chat":
        if chat_id in user_sessions:
            for msg_id in user_sessions[chat_id]['msgs']:
                try: bot.delete_message(chat_id, msg_id)
                except: pass
            user_sessions[chat_id]['msgs'] = []
        handle_start(call.message)

    # UPDATED: Now shows 5K, 10K, 15K, 20K for Username Only
    elif call.data == "path_username":
        if not data: return
        local_part = data['email'].split("@")[0]
        possible = 2 ** sum(1 for c in local_part if c.isalpha())

        markup = types.InlineKeyboardMarkup(row_width=2)
        btn5 = types.InlineKeyboardButton("📥 5K Mails 📥", callback_data="gen_5000_user")
        btn10 = types.InlineKeyboardButton("📥 10K Mails 📥", callback_data="gen_10000_user")
        btn15 = types.InlineKeyboardButton("📥 15K Mails 📥", callback_data="gen_15000_user")
        btn20 = types.InlineKeyboardButton("📥 20K Mails 📥", callback_data="gen_20000_user")
        markup.add(btn5, btn10, btn15, btn20)

        bot.edit_message_text(f"<b>📊 MAX POSSIBLE (Username):</b> {possible:,}\n<b>CHOOSE QUANTITY:</b>", 
                              chat_id, call.message.message_id, parse_mode="HTML", reply_markup=markup)

    elif call.data == "path_full":
        if not data: return
        email = data['email']
        possible = 2 ** sum(1 for c in email if c.isalpha())

        markup = types.InlineKeyboardMarkup(row_width=2)
        btn5 = types.InlineKeyboardButton("📥 5K Mails 📥", callback_data="gen_5000_full")
        btn10 = types.InlineKeyboardButton("📥 10K Mails 📥", callback_data="gen_10000_full")
        btn15 = types.InlineKeyboardButton("📥 15K Mails 📥", callback_data="gen_15000_full")
        btn20 = types.InlineKeyboardButton("📥 20K Mails 📥", callback_data="gen_20000_full")
        markup.add(btn5, btn10, btn15, btn20)

        bot.edit_message_text(f"<b>📊 MAX POSSIBLE (Full):</b> {possible:,}\n<b>CHOOSE QUANTITY:</b>", 
                              chat_id, call.message.message_id, parse_mode="HTML", reply_markup=markup)

    elif call.data.startswith("gen_"):
        _, limit, mode = call.data.split("_")
        process_generation(call.message, data['email'], int(limit), mode)

@bot.message_handler(func=lambda message: True)
def handle_email_input(message):
    if message.text.startswith('/'): return
    email = message.text.strip()
    if "@" not in email:
        bot.reply_to(message, "<b>❌ ERROR: Invalid email.</b>")
        return

    if message.chat.id not in user_sessions:
        user_sessions[message.chat.id] = {'msgs': []}

    user_sessions[message.chat.id]['email'] = email

    calc_text = "<b>👇 CHOOSE YOUR VARIANT STYLE:</b>"
    calc_msg = bot.reply_to(message, calc_text, parse_mode="HTML", reply_markup=get_variant_choice_markup())
    user_sessions[message.chat.id]['msgs'].extend([message.message_id, calc_msg.message_id])

def process_generation(message, email, limit, mode):
    try:
        local_part, domain = email.split("@")
        variants = set()

        test_str = local_part if mode == "user" else email
        max_possible = 2 ** sum(1 for c in test_str if c.isalpha())
        actual_limit = min(limit, max_possible)

        while len(variants) < actual_limit:
            new_local = ''.join(random.choice([c.lower(), c.upper()]) if c.isalpha() else c for c in local_part)
            if mode == "full":
                new_domain = ''.join(random.choice([c.lower(), c.upper()]) if c.isalpha() else c for c in domain)
                variants.add(f"{new_local}@{new_domain}")
            else:
                variants.add(f"{new_local}@{domain.lower()}")

        output_data = "\n".join(sorted(list(variants)))
        bio = BytesIO(output_data.encode('utf-8'))
        bio.name = f"{mode}_results.txt"

        bot.send_document(
            message.chat.id, 
            bio, 
            caption=f"<b>✅ {len(variants):,} {mode.upper()} Variants Generated.</b>",
            parse_mode="HTML",
            reply_markup=get_combined_markup()
        )

    except Exception as e:
        bot.send_message(message.chat.id, f"<b>❌ ERROR:</b> {e}")

if __name__ == "__main__":
    bot.infinity_polling(skip_pending=True)