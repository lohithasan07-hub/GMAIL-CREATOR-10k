import telebot
import random
import io
import os
from telebot import types

API_TOKEN = os.getenv("BOT_TOKEN", "8338478408:AAEV3otptv8Udec344Pnj3n_57exdMy1KwU")
bot = telebot.TeleBot(API_TOKEN, parse_mode="HTML")

# সেশনে এখন 'last_msg_id' ও সেভ হবে
sessions = {}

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

def get_email_buttons(chat_id):
    data = sessions.get(chat_id)
    variants = data.get('variants', [])
    
    if not variants:
        return "⚠️ <b>সব ইমেইল শেষ!</b>\nনতুন করে ইমেইল এড্রেস পাঠান।", None

    text = f"📧 <b>Available: {len(variants)}</b>\n<i>নিচের বাটনে ক্লিক করলে সেটা কপি করতে পারবেন এবং লিস্ট থেকে মুছে যাবে।</i>"
    
    markup = types.InlineKeyboardMarkup(row_width=1)
    for i, mail in enumerate(variants):
        markup.add(types.InlineKeyboardButton(mail, callback_data=f"take_{i}"))
    
    markup.add(types.InlineKeyboardButton("🔄 New Email / Reset", callback_data="back_to_main"))
    return text, markup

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
    
    # সেশন ডেটা ইনিশিয়ালাইজেশন
    sessions[message.chat.id] = {
        'base_email': email, 
        'variants': generate_variants(email, 15),
        'last_copy_id': None  # আগের কপি মেসেজের আইডি রাখার জন্য
    }
    
    text, markup = get_email_buttons(message.chat.id)
    bot.send_message(message.chat.id, text, reply_markup=markup)

@bot.callback_query_handler(func=lambda c: True)
def handle_actions(call):
    chat_id = call.message.chat.id
    user_data = sessions.get(chat_id)

    if not user_data:
        bot.answer_callback_query(call.id, "Session expired! Send email again.")
        return

    if call.data == "back_to_main":
        bot.edit_message_text("📥 <b>SEND AN EMAIL ADDRESS:</b>", chat_id, call.message.message_id)
        return

    if call.data.startswith("take_"):
        index = int(call.data.split("_")[1])
        
        if index < len(user_data['variants']):
            # ১. আগের কপি মেসেজ থাকলে সেটা ডিলিট করা
            if user_data.get('last_copy_id'):
                try:
                    bot.delete_message(chat_id, user_data['last_copy_id'])
                except:
                    pass # মেসেজ অলরেডি ডিলিট হয়ে থাকলে ইগনোর করবে

            # ২. লিস্ট থেকে ইমেইল বের করা
            selected_email = user_data['variants'].pop(index)
            
            # ৩. নতুন কপি করার মেসেজ পাঠানো
            sent_msg = bot.send_message(chat_id, f"<code>{selected_email}</code>")
            
            # ৪. নতুন মেসেজ আইডি সেভ করা যাতে পরের বার ডিলিট করা যায়
            user_data['last_copy_id'] = sent_msg.message_id
            
            # ৫. মেইন মেনু আপডেট করা
            text, markup = get_email_buttons(chat_id)
            try:
                if markup:
                    bot.edit_message_text(text, chat_id, call.message.message_id, reply_markup=markup)
                else:
                    bot.edit_message_text(text, chat_id, call.message.message_id)
            except:
                pass
            
            bot.answer_callback_query(call.id, "Copied!")

if __name__ == "__main__":
    print("Bot is running...")
    bot.infinity_polling()
