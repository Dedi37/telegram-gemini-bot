import os
import logging
from dotenv import load_dotenv
from flask import Flask, request
import telebot
import google.generativeai as genai

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

load_dotenv()

TELEGRAM_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
AUTHORIZED_USERS = os.getenv("AUTHORIZED_USERS", "")
RENDER_EXTERNAL_URL = os.getenv("RENDER_EXTERNAL_URL")  # otomatis diisi oleh Render

if not TELEGRAM_TOKEN or not GEMINI_API_KEY:
    raise RuntimeError("TELEGRAM_BOT_TOKEN atau GEMINI_API_KEY belum diisi")

AUTHORIZED_IDS = [int(uid.strip()) for uid in AUTHORIZED_USERS.split(",") if uid.strip()]

genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel("gemini-2.5-flash")

bot = telebot.TeleBot(TELEGRAM_TOKEN, parse_mode="Markdown")
app = Flask(__name__)

chat_sessions = {}


def is_authorized(user_id: int) -> bool:
    if not AUTHORIZED_IDS:
        return True
    return user_id in AUTHORIZED_IDS


def get_session(user_id: int):
    if user_id not in chat_sessions:
        chat_sessions[user_id] = model.start_chat(history=[])
    return chat_sessions[user_id]


@bot.message_handler(commands=["start"])
def handle_start(message):
    bot.reply_to(
        message,
        "Halo! Saya asisten pribadi berbasis Gemini AI.\n\n"
        "Ketik apa saja untuk mulai chat.\n"
        "Ketik /reset untuk mulai percakapan baru.\n"
        f"\nUser ID Anda: `{message.from_user.id}`",
    )


@bot.message_handler(commands=["reset"])
def handle_reset(message):
    chat_sessions.pop(message.from_user.id, None)
    bot.reply_to(message, "Riwayat percakapan sudah direset.")


@bot.message_handler(func=lambda m: True, content_types=["text"])
def handle_text(message):
    user_id = message.from_user.id
    if not is_authorized(user_id):
        bot.reply_to(message, "Maaf, bot ini bersifat pribadi.")
        return
    try:
        convo = get_session(user_id)
        response = convo.send_message(message.text)
        bot.reply_to(message, response.text)
    except Exception as e:
        logger.error(f"Error: {e}")
        bot.reply_to(message, "Maaf, terjadi error. Coba lagi sebentar ya.")


# ── Endpoint yang dipanggil Telegram setiap ada pesan baru ──
@app.route(f"/webhook/{TELEGRAM_TOKEN}", methods=["POST"])
def telegram_webhook():
    update = telebot.types.Update.de_json(request.stream.read().decode("utf-8"))
    bot.process_new_updates([update])
    return "OK", 200


# ── Endpoint kosong, supaya Render mendeteksi service ini hidup ──
@app.route("/", methods=["GET"])
def health_check():
    return "Bot is running", 200


def setup_webhook():
    bot.remove_webhook()
    if RENDER_EXTERNAL_URL:
        webhook_url = f"{RENDER_EXTERNAL_URL}/webhook/{TELEGRAM_TOKEN}"
        bot.set_webhook(url=webhook_url)
        logger.info(f"Webhook diset ke: {webhook_url}")
    else:
        logger.warning("RENDER_EXTERNAL_URL belum ada, webhook belum diset otomatis.")


if __name__ == "__main__":
    setup_webhook()
    port = int(os.getenv("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
