# Bot Telegram Pribadi + Gemini AI — Panduan Lengkap

Bot ini hanya akan merespons Telegram ID yang Anda daftarkan di `AUTHORIZED_USERS`,
supaya orang lain tidak bisa memakai kuota API Gemini Anda.

## 1. Buat Bot di Telegram

1. Buka Telegram, cari **@BotFather**.
2. Kirim `/newbot`.
3. Ikuti instruksi: beri nama bot (bebas) dan username (harus diakhiri `bot`, contoh: `sanu_assistant_bot`).
4. BotFather akan memberi **token** seperti: `123456789:ABCdefGhIJKlmNoPQRstuVWXyz`.
   Simpan ini — ini kunci ke bot Anda, jangan dibagikan ke siapa pun.

> Akun Telegram pribadi Anda **tetap aman** dipakai untuk langkah ini. Membuat bot
> tidak mengubah atau membahayakan akun utama Anda — bot adalah entitas terpisah.

## 2. Buat API Key Gemini (Gratis)

1. Buka https://aistudio.google.com/
2. Login dengan akun Google.
3. Klik **Get API Key** → **Create API Key**.
4. Salin API key yang muncul.

> Catatan: free tier Gemini punya limit request per menit. Untuk pemakaian pribadi
> sehari-hari, ini biasanya cukup. Kalau nanti kena limit, Anda bisa tambah API key
> kedua dan kita atur rotasi key.

## 3. Dapatkan Telegram User ID Anda

1. Jalankan bot dulu (lihat langkah 4) walau belum diisi `AUTHORIZED_USERS`.
2. Chat bot Anda, ketik `/start`.
3. Bot akan membalas dan menampilkan User ID Anda. Salin angka itu.
4. (Alternatif tanpa jalankan bot dulu: chat `@userinfobot` di Telegram, dia akan
   langsung menunjukkan ID Anda.)

## 4. Setup & Jalankan di Komputer

```bash
# 1. Masuk ke folder project
cd telegram-gemini-bot

# 2. Buat virtual environment (disarankan, biar rapi)
python -m venv venv
source venv/bin/activate        # Mac/Linux
venv\Scripts\activate           # Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Salin .env.example jadi .env, lalu isi dengan data Anda
cp .env.example .env
```

Edit file `.env`:
```
TELEGRAM_BOT_TOKEN=token_dari_botfather
GEMINI_API_KEY=apikey_dari_google_ai_studio
AUTHORIZED_USERS=user_id_anda
```

Jalankan bot:
```bash
python main.py
```

Kalau muncul log `Bot mulai berjalan (polling)...` tanpa error, bot sudah aktif.
Buka Telegram, chat bot Anda, dan coba kirim pesan apa saja.

## 5. Perintah yang Tersedia

- `/start` — info bot + menampilkan User ID Anda
- `/reset` — hapus riwayat percakapan, mulai topik baru
- Ketik teks bebas — akan dijawab oleh Gemini, dengan konteks percakapan sebelumnya

## 6. Supaya Bot Tetap Jalan 24 Jam (Tidak Hanya Saat Laptop Nyala)

Saat ini bot jalan dengan **polling** — artinya harus ada proses `python main.py`
yang terus aktif. Pilihannya:

- **Sementara/belajar**: cukup jalankan di laptop, biarkan terminal terbuka.
- **Supaya selalu online**: deploy ke server kecil (VPS murah) atau platform gratis
  seperti Railway/Render yang mendukung proses long-running (bukan serverless,
  karena polling butuh proses yang terus jalan, beda dengan webhook).

Kalau nanti sudah nyaman dengan versi dasar ini, kita bisa upgrade ke versi
webhook + deploy gratis supaya tidak perlu laptop nyala terus.

## 7. Hal yang Perlu Diingat

- **Jangan upload `.env` ke GitHub publik** — tambahkan `.env` ke `.gitignore`.
- **AUTHORIZED_USERS wajib diisi** untuk pemakaian pribadi — kalau dikosongkan,
  siapa saja yang menemukan username bot Anda bisa chat dan memakai kuota API Anda.
- Riwayat chat saat ini disimpan **di memori** (hilang kalau bot di-restart).
  Kalau nanti perlu riwayat permanen, bisa ditambahkan penyimpanan ke file/database.

## 8. Langkah Selanjutnya (Opsional)

Setelah ini jalan stabil, beberapa pengembangan yang bisa ditambahkan:
- Input data ke Google Sheets lewat perintah khusus di bot
- Dukungan kirim foto (misal foto struk/produk) untuk dianalisis Gemini
- Deploy ke server supaya online 24 jam tanpa laptop
