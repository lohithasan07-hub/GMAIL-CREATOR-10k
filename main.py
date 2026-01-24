import telebot
import random
import io
import os
from telebot import types

API_TOKEN = os.getenv("BOT_TOKEN", "8338478408:AAEV3otptv8Udec344Pnj3n_57exdMy1KwU")
bot = telebot.TeleBot(API_TOKEN, parse_mode="HTML")

sessions = {}

def get_gmail_menu():
    markup = types.InlineKeyboardMarkup(row_width=1)
    markup.add(
        types.InlineKeyboardButton("🚀 Gmail Generate 10K (File)", callback_data="gen_10k_file"),
        types.InlineKeyboardButton("📧 Gmail Generate 25 (Text)", callback_data="gen_25_text")
    )
    return markup

# লিস্ট এবং বাটন জেনারেট করার ফাংশন
def get_updated_list_markup(chat_id):
    data = sessions.get(chat_id)
    variants = data['variants']
    clicked = data['clicked']
    
    # উপরের টেক্সট লিস্ট তৈরি (বোল্ড এবং টিক সহ)
    res_text = "✅ <b>Generated 25 Variants:</b>\n"
    res_text += "<i>Tap on an email to copy it</i>\n\n"
    
    for i, mail in enumerate(variants):
        if i in clicked:
            res_text += f"{i+1}. <b>{mail}</b> ✅\n" # ক্লিক করলে বোল্ড এবং টিক
        else:
            res_text += f"{i+1}. <code>{mail}</code>\n" # নরমাল থাকলে কপি করা যাবে
            
    # নিচের বাটন গ্রিড তৈরি (৫টা করে এক লাইনে)
    markup = types.InlineKeyboardMarkup(row_width=5)
    buttons = []
    for i in range(len(variants)):
        label = f"✅ {i+1}" if i in clicked else f"{i+1}"
        buttons.append(types.InlineKeyboardButton(label, callback_data=f"mark_{i}"))
    
    markup.add(*buttons)
    markup.add(types.InlineKeyboardButton("🔄 New Email", callback_data="back_to_main"))
    
    return res_text, markup

def generate_variants(email, count):
    try:
        local, domain = email.split("@")
        domain = domain.lower()
        results = set()
        while len(results) < count:
            new_local = "".join(random.choice([c.lower(), c.upper()]) if c.isalpha() else c for c in local)
            results.add(f"{new_local}@{domain}")
        return list(results)
    except: return []

@bot.message_handler(commands=['start'])
def start_cmd(message):
    welcome_text = "🎉 <b>EMAIL VARIANT BOT ACTIVE</b>\n📥 <b>SEND AN EMAIL ADDRESS:</b>"
    bot.send_message(message.chat.id, welcome_text)

@bot.message_handler(func=lambda m: True)
def email_input(message):
    email = message.text.strip()
    if "@" not in email:
        bot.reply_to(message, "❌ <b>Invalid format!</b>")
        return
    sessions[message.chat.id] = {'base_email': email, 'variants': [], 'clicked': []}
    bot.send_message(message.chat.id, f"🎯 Target: <b>{email}</b>\n👇 <b>Select mode:</b>", reply_markup=get_gmail_menu())

@bot.callback_query_handler(func=lambda c: True)
def handle_actions(call):
    chat_id = call.message.chat.id
    user_data = sessions.get(chat_id)

    if call.data == "back_to_main":
        bot.edit_message_text("📥 <b>SEND AN EMAIL ADDRESS:</b>", chat_id, call.message.message_id)
        return

    if not user_data:
        bot.answer_callback_query(call.id, "Session expired!", show_alert=True)
        return

    if call.data == "gen_25_text":
        user_data['variants'] = generate_variants(user_data['base_email'], 25)
        user_data['clicked'] = []
        text, markup = get_updated_list_markup(chat_id)
        bot.edit_message_text(text, chat_id, call.message.message_id, reply_markup=markup)

    elif call.data.startswith("mark_"):
        index = int(call.data.split("_")[1])
        if index not in user_data['clicked']:
            user_data['clicked'].append(index)
        
        text, markup = get_updated_list_markup(chat_id)
        # শুধু মেসেজটি আপডেট হবে, নতুন কোনো মেসেজ যাবে না
        try:
            bot.edit_message_text(text, chat_id, call.message.message_id, reply_markup=markup)
        except:
            pass
        bot.answer_callback_query(call.id, "Marked as Used!")

    elif call.data == "gen_10k_file":
        status_msg = bot.send_message(chat_id, "⏳ Generating...")
        variants = generate_variants(user_data['base_email'], 10000)
        file_buffer = io.BytesIO("\n".join(variants).encode('utf-8'))
        file_buffer.name = "10K_Emails.txt"
        bot.delete_message(chat_id, status_msg.message_id)
        bot.send_document(chat_id, file_buffer, caption="📦 10K Bulk Complete", reply_markup=get_gmail_menu())

if __name__ == "__main__":
    bot.infinity_polling()
