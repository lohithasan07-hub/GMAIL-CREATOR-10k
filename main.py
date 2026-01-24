import telebot
import random
import io
import os
from telebot import types

API_TOKEN = os.getenv("8338478408:AAEV3otptv8Udec344Pnj3n_57exdMy1KwU")
bot = telebot.TeleBot(API_TOKEN, parse_mode="HTML")

sessions = {}



def get_gmail_menu():
    """Main menu with your specific button names"""
    markup = types.InlineKeyboardMarkup(row_width=1)
    markup.add(
        types.InlineKeyboardButton("🚀 Gmail Generate 10K",
                                   callback_data="gen_10k_file"),
        types.InlineKeyboardButton("📧 Gmail Generate",
                                   callback_data="gen_25_text"))
    return markup


def restart_markup():
    markup = types.InlineKeyboardMarkup()
    markup.add(
        types.InlineKeyboardButton("🔄 New Email",
                                   callback_data="back_to_main"))
    return markup


# ---------- LOGIC ----------


def generate_variants(email, count):
    """Generates unique case variations for the username ONLY"""
    try:
        local, domain = email.split("@")
        domain = domain.lower()  # Ensure domain is always lowercase
        results = set()

        # Safety limit to avoid infinite loops
        max_attempts = count * 25
        attempts = 0

        while len(results) < count and attempts < max_attempts:
            attempts += 1
            # Randomize cases for local part (username) only
            new_local = "".join(
                random.choice([c.lower(), c.upper()]) if c.isalpha() else c
                for c in local)
            # Domain stays strictly as it was (lowercase)
            results.add(f"{new_local}@{domain}")

        return list(results)
    except Exception:
        return []


# ---------- HANDLERS ----------


@bot.message_handler(commands=['start'])
def start_cmd(message):
    welcome_text = ("🎉 <b>EMAIL VARIANT BOT ACTIVE</b> 🤖\n\n"
                    "💥 <b>Created By</b> @Lohit_69💎\n\n"
                    "📥 <b>SEND AN EMAIL ADDRESS:</b>")
    bot.send_message(message.chat.id,
                     welcome_text,
                     reply_markup=types.ReplyKeyboardRemove())


@bot.message_handler(func=lambda m: True)
def email_input(message):
    email = message.text.strip()
    if "@" not in email:
        bot.reply_to(message,
                     "❌ <b>Invalid format!</b> Please send a valid email.")
        return

    sessions[message.chat.id] = email
    bot.send_message(message.chat.id,
                     "👇 <b>Select your generation mode:</b>",
                     reply_markup=get_gmail_menu())


@bot.callback_query_handler(func=lambda c: True)
def handle_actions(call):
    chat_id = call.message.chat.id
    email = sessions.get(chat_id)

    if call.data == "back_to_main":
        bot.edit_message_text("📥 <b>SEND AN EMAIL ADDRESS:</b>", chat_id,
                              call.message.message_id)
        return

    if not email:
        bot.answer_callback_query(call.id,
                                  "Session expired. Send email again.",
                                  show_alert=True)
        return

    # 1. Gmail Generate (25 Variants - Text Output)
    if call.data == "gen_25_text":
        bot.answer_callback_query(call.id, "Generating 25 variants...")
        variants = generate_variants(email, 25)

        # FIXED: Removed 'f' prefix from string without placeholders to fix diagnostics
        res_text = "✅ <b>Generated 25 Variants:</b>\n\n"
        for mail in variants:
            res_text += f"<code>{mail}</code>\n"

        res_text += "\n<i>💡 Tap any email to copy it individually!</i>"
        bot.send_message(chat_id, res_text, reply_markup=restart_markup())

    # 2. Gmail Generate 10K (10,000 Variants - File Output)
    elif call.data == "gen_10k_file":
        bot.answer_callback_query(call.id, "Preparing 10K file...")

        status_msg = bot.send_message(
            chat_id,
            "⏳ <b>Generating 10,000 variations...</b>\n<i>This may take a few seconds.</i>"
        )

        variants = generate_variants(email, 10000)

        file_buffer = io.BytesIO("\n".join(variants).encode('utf-8'))
        file_buffer.name = f"10k_variants_{email.split('@')[0]}.txt"

        bot.delete_message(chat_id, status_msg.message_id)
        bot.send_document(
            chat_id,
            file_buffer,
            caption=
            f"📦 <b>10K Bulk Complete</b>\n🎯 <b>Target:</b> {email}\n💎 <b>By:</b> @Lohit_69",
            reply_markup=restart_markup())


# ---------- RUN ----------

if __name__ == "__main__":
    print("Bot is active and running...")
    # infinity_polling is better for Railway/Server stability
    bot.infinity_polling()
