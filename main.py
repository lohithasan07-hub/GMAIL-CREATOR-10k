import telebot
import random
import io
import os
from telebot import types

API_TOKEN = os.getenv("BOT_TOKEN", "8338478408:AAEV3otptv8Udec344Pnj3n_57exdMy1KwU")
bot = telebot.TeleBot(API_TOKEN, parse_mode="HTML")

# সেশনে এখন ইমেইল লিস্ট এবং কোনগুলো ক্লিক করা হয়েছে তাও সেভ থাকবে
sessions = {}

def get_gmail_menu():
    markup = types.InlineKeyboardMarkup(row_width=1)
    markup.add(
        types.InlineKeyboardButton("🚀 Gmail Generate 10K", callback_data="gen_10k_file"),
        types.InlineKeyboardButton("📧 Gmail Generate 25", callback_data="gen_25_text")
    )
    return markup

# এই ফাংশনটি বাটনের লিস্ট তৈরি করবে
def generate_email_buttons(chat_id):
    data = sessions.get(chat_id, {})
    variants = data.get('variants', [])
    clicked_indices = data.get('clicked', [])
    
    markup = types.InlineKeyboardMarkup(row_width=1)
    for i, mail in enumerate(variants):
        # যদি এই ইন্ডেক্সটি ক্লিক করা হয়ে থাকে তবে টিক চিহ্ন এবং বোল্ড ভাব আসবে
        prefix = "✅ " if i in clicked_indices else "📧 "
        button_text = f"{prefix}{mail}"
        markup.add(types.InlineKeyboardButton(button_text, callback_data=f"copy_{i}"))
    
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
    sessions[message.chat.id] = {'base_email': email, 'variants': [], 'clicked': []}
    bot.send_message(message.chat.id, f"🎯 Target: <b>{email}</b>\n👇 <b>Select mode:</b>", reply_markup=get_gmail_menu())

@bot.callback_query_handler(func=lambda c: True)
def handle_actions(call):
    chat_id = call.message.chat.id
    user_session = sessions.get(chat_id)

    if call.data == "back_to_main":
        bot.edit_message_text("📥 <b>SEND AN EMAIL ADDRESS:</b>", chat_id, call.message.message_id)
        return

    if not user_session:
        bot.answer_callback_query(call.id, "Session expired. Please send email again.", show_alert=True)
        return

    # ২৫টি ইমেইল জেনারেট করার লজিক
    if call.data == "gen_25_text":
        email = user_session['base_email']
        variants = generate_variants(email, 25)
        user_session['variants'] = variants
        user_session['clicked'] = [] # রিসেট ক্লিক লিস্ট
        
        bot.edit_message_text("✅ <b>Select an email to copy:</b>\n(Clicked ones will be marked with ✅)", 
                              chat_id, call.message.message_id, 
                              reply_markup=generate_email_buttons(chat_id))

    # ইমেইল বাটনে ক্লিক করলে যা হবে
    elif call.data.startswith("copy_"):
        index = int(call.data.split("_")[1])
        if index not in user_session['clicked']:
            user_session['clicked'].append(index)
            
        selected_email = user_session['variants'][index]
        
        # ইউজারকে ইমেইলটা আলাদাভাবে পাঠানো কপি করার সুবিধার জন্য
        bot.answer_callback_query(call.id, f"Selected: {selected_email}")
        
        # মেসেজ আপডেট করা যাতে টিক চিহ্ন দেখা যায়
        try:
            bot.edit_message_reply_markup(chat_id, call.message.message_id, 
                                          reply_markup=generate_email_buttons(chat_id))
        except Exception:
            pass # মেসেজ এডিট না হলে সমস্যা নেই
        
        # ইমেইলটি চ্যাটে পাঠানো যাতে ইউজার কপি করতে পারে
        bot.send_message(chat_id, f"<code>{selected_email}</code>", parse_mode="HTML")

    # ফাইল জেনারেট করার লজিক (আগের মতোই)
    elif call.data == "gen_10k_file":
        email = user_session['base_email']
        status_msg = bot.send_message(chat_id, "⏳ <b>Generating 10,000 variations...</b>")
        variants = generate_variants(email, 10000)
        file_buffer = io.BytesIO("\n".join(variants).encode('utf-8'))
        file_buffer.name = f"LISTED_10000_Variants.txt"
        
        bot.delete_message(chat_id, status_msg.message_id)
        bot.send_document(
            chat_id, 
            file_buffer, 
            caption=f"📦 <b>10K Bulk Complete</b>\n🎯 <b>Target:</b> {email}", 
            reply_markup=get_gmail_menu()
        )

if __name__ == "__main__":
    print("Bot is starting...")
    bot.infinity_polling()
