import telebot
import random
import io
import os
from telebot import types

# Fixed Token Logic:
# It looks for a variable named 'BOT_TOKEN' in Railway settings.
# If not found, it uses the hardcoded token below.
API_TOKEN = os.getenv("BOT_TOKEN", "8338478408:AAEV3otptv8Udec344Pnj3n_57exdMy1KwU")
bot = telebot.TeleBot(API_TOKEN, parse_mode="HTML")

sessions = {}

def get_gmail_menu():
    markup = types.InlineKeyboardMarkup(row_width=1)
    markup.add(
        types.InlineKeyboardButton("🚀 Gmail Generate 10K", callback_data="gen_10k_file"),
        types.InlineKeyboardButton("📧 Gmail Generate", callback_data="gen_25_text")
    )
    return markup

def restart_markup():
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("🔄 New Email", callback_data="back_to_main"))
    return markup

def generate_variants(email, count):
    try:
        local, domain = email.split("@")
        domain = domain.lower()
        results = set()
        max_attempts = count * 20
        attempts = 0
        while len(results) < count and attempts < max_attempts:
            attempts += 1
            new_local = "".join(random.choice([c.lower(), c.upper()]) if c.isalpha() else c for c in local)
            results.add(f"{new_local}@{domain}")
        return list(results)
    except Exception:
        return []

@bot.message_handler(commands=['start'])
def start_cmd(message):
    welcome_text = ("🎉 <b>EMAIL VARIANT BOT ACTIVE</b> 🤖\n\n"
                    "💥 <b>Created By</b> @Lohit_69💎\n\n"
                    "📥 <b>SEND AN EMAIL ADDRESS:</b>")
    bot.send_message(message.chat.id, welcome_text)

@bot.message_handler(func=lambda m: True)
def email_input(message):
    email = message.text.strip()
    if "@" not in email:
        bot.reply_to(message, "❌ <b>Invalid format!</b>")
        return
    sessions[message.chat.id] = email
    bot.send_message(message.chat.id, "👇 <b>Select mode:</b>", reply_markup=get_gmail_menu())

@bot.callback_query_handler(func=lambda c: True)
def handle_actions(call):
    chat_id = call.message.chat.id
    email = sessions.get(chat_id)
    if call.data == "back_to_main":
        bot.edit_message_text("📥 <b>SEND AN EMAIL ADDRESS:</b>", chat_id, call.message.message_id)
        return
    if not email:
        bot.answer_callback_query(call.id, "Session expired.", show_alert=True)
        return

    if call.data == "gen_25_text":
        variants = generate_variants(email, 25)
        res_text = "✅ <b>Generated 25 Variants:</b>\n\n"
        for mail in variants:
            res_text += f"<code>{mail}</code>\n"
        bot.send_message(chat_id, res_text, reply_markup=restart_markup())

    elif call.data == "gen_10k_file":
        status_msg = bot.send_message(chat_id, "⏳ <b>Generating 10,000 variations...</b>")
        variants = generate_variants(email, 10000)
        file_buffer = io.BytesIO("\n".join(variants).encode('utf-8'))
        
        # SMART NAMING
        file_buffer.name = f"LISTED_10000_Numbers.txt"
        
        bot.delete_message(chat_id, status_msg.message_id)
        bot.send_document(
            chat_id, 
            file_buffer, 
            caption=f"📦 <b>10K Bulk Complete</b>\n🎯 <b>Target:</b> {email}", 
            reply_markup=restart_markup()
        )

if __name__ == "__main__":
    print("Bot is starting...")
    bot.infinity_polling()
