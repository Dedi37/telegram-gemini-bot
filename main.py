import os
import logging
from dotenv import load_dotenv
import telebot
import google.generativeai as genai

# ── Setup logging (biar kelihatan kalau ada error di terminal) ──
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ── Load .env ──
load_dotenv()

TELEGRAM_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
AUTHORIZED_USERS = os.getenv("AUTHORIZED_USERS", "")  # contoh: "123456789,987654321"

if not TELEGRAM_TOKEN or not GEMINI_API_KEY:
    raise RuntimeError("TELEGRAM_BOT_TOKEN atau GEMINI_API_KEY belum diisi di file .env")

# Ubah string "123,456" jadi list of int. Kalau kosong, semua orang bisa akses (TIDAK disarankan).
AUTHORIZED_IDS = [int(uid.strip()) for uid in AUTHORIZED_USERS.split(",") if uid.strip()]

# ── Setup Gemini ──
genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel("gemini-2.5-flash")  # model gratis & cepat

# ── Setup Telegram bot ──
bot = telebot.TeleBot(TELEGRAM_TOKEN, parse_mode="Markdown")

# Simpan riwayat chat per user (in-memory, hilang kalau bot restart)
chat_sessions = {}


def is_authorized(user_id: int) -> bool:
    # Kalau AUTHORIZED_IDS kosong, anggap mode terbuka (tidak disarankan untuk produksi)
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
        "Ketik /reset untuk mulai percakapan baru (hapus riwayat).\n"
        f"\nUser ID Anda: `{message.from_user.id}`\n"
        "(simpan ID ini untuk dimasukkan ke AUTHORIZED_USERS di .env)",
    )


@bot.message_handler(commands=["reset"])
def handle_reset(message):
    chat_sessions.pop(message.from_user.id, None)
    bot.reply_to(message, "Riwayat percakapan sudah direset.")


@bot.message_handler(func=lambda m: True, content_types=["text"])
def handle_text(message):
    user_id = message.from_user.id

    if not is_authorized(user_id):
        bot.reply_to(
            message,
            "Maaf, bot ini bersifat pribadi dan belum mengizinkan akses Anda.",
        )
        logger.warning(f"Akses ditolak untuk user_id={user_id}")
        return

    try:
        bot.send_chat_action(message.chat.id, "typing")
        convo = get_session(user_id)
        response = convo.send_message(message.text)
        bot.reply_to(message, response.text)
    except Exception as e:
        logger.error(f"Error saat proses pesan: {e}")
        bot.reply_to(message, "Maaf, terjadi error. Coba lagi sebentar ya.")


if __name__ == "__main__":
    logger.info("Bot mulai berjalan (polling)...")
    bot.infinity_polling()
