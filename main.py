import telebot
from telebot import types
import json
import os

# Bot tokenini kiriting (BotFather'dan olingan)
BOT_TOKEN = '7703948617:AAEvOGMInR7nSdjVgkXH9ItB-pGnV3z3pnA'   # <<< yangi tokeningizni shu yerga qo'ying
bot = telebot.TeleBot(BOT_TOKEN)

# Kinolar ma'lumotlar bazasi - JSON faylda saqlanadi
MOVIES_FILE = 'movies_data.json'

# Dastlabki kinolar bazasi
default_movies = {
    'KN001': {
        'title': 'Titanik',
        'year': '1997',
        'genre': 'Drama, Romantika',
        'description': 'Kemada sodir bo\'lgan sevgi va fojia haqida',
        'file_id': None,
        'file_url': None
    },
    'KN002': {
        'title': 'Avatar',
        'year': '2009',
        'genre': 'Fantastika, Sarguzasht',
        'description': 'Pandora sayyorasidagi hayot haqida',
        'file_id': None,
        'file_url': None
    }
}


# JSON fayldan kinolarni yuklash
def load_movies():
    if os.path.exists(MOVIES_FILE):
        with open(MOVIES_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    else:
        save_movies(default_movies)
        return default_movies


# JSON faylga kinolarni saqlash
def save_movies(movies):
    with open(MOVIES_FILE, 'w', encoding='utf-8') as f:
        json.dump(movies, f, ensure_ascii=False, indent=2)


movies_db = load_movies()

# Admin ID
ADMIN_ID = 7597115036   # Sizning ID'ingiz


# /start
@bot.message_handler(commands=['start'])
def send_welcome(message):
    welcome_text = """
🎬 Kino Botga xush kelibsiz!

Kino kodini kiriting va men sizga kinoni topib beraman.

Masalan: KN001

📋 Buyruqlar:
/list - Barcha kinolar ro'yxati
/help - Yordam
    """

    markup = types.InlineKeyboardMarkup()

    # Admin bilan bog‘lanish tugmasi
    contact_admin = types.InlineKeyboardButton(
        "👨‍💼 Admin bilan bog‘lanish",
        url="https://t.me/isokjnv"
    )
    markup.add(contact_admin)

    # Admin uchun maxsus tugma
    if message.from_user.id == ADMIN_ID:
        admin_btn = types.InlineKeyboardButton(
            "➕ Kino qo‘shish", callback_data="admin_add"
        )
        markup.add(admin_btn)

    bot.send_message(message.chat.id, welcome_text, reply_markup=markup)



@bot.callback_query_handler(func=lambda call: call.data == "admin_add")
def admin_add_button(call):
    bot.answer_callback_query(call.id)
    bot.send_message(call.message.chat.id, "/addmovie")



# /help
@bot.message_handler(commands=['help'])
def send_help(message):
    help_text = """
📖 Yordam:

1️⃣ Kino kodini kiriting (masalan: KN001)
2️⃣ Men sizga kino ma'lumotlarini ko'rsataman
3️⃣ "Yuklab olish" tugmasini bosing

🔍 /list - Barcha kinolar ro'yxati
    """
    bot.reply_to(message, help_text)



# /list
@bot.message_handler(commands=['list'])
def list_movies(message):
    if not movies_db:
        bot.reply_to(message, "❌ Hozircha kinolar bazasi bo'sh")
        return

    list_text = "📽 Mavjud kinolar ro'yxati:\n\n"
    for code, movie in movies_db.items():
        status = "✅" if (movie.get('file_id') or movie.get('file_url')) else "⏳"
        list_text += f"{status} {code} - {movie['title']} ({movie['year']})\n"

    list_text += "\n✅ - Mavjud\n⏳ - Fayl yuklanmagan"
    bot.reply_to(message, list_text)



# Admin: Kino qo'shish
@bot.message_handler(commands=['addmovie'])
def add_movie_start(message):
    if message.from_user.id != ADMIN_ID:
        bot.reply_to(message, "❌ Bu buyruq faqat admin uchun")
        return

    msg = bot.reply_to(message, """
📝 Yangi kino qo'shish:

KOD|NOM|YIL|JANR|TAVSIF

Masalan:
KN005|Spider-Man|2002|Action, Adventure|Peter Parker haqida

Keyin video faylni yuboring.
    """)
    bot.register_next_step_handler(msg, process_movie_info)



def process_movie_info(message):
    try:
        parts = message.text.split('|')
        if len(parts) != 5:
            bot.reply_to(message, "❌ Noto'g'ri format! /addmovie dan boshlang")
            return

        code, title, year, genre, desc = [p.strip() for p in parts]

        temp_data = {
            'code': code,
            'title': title,
            'year': year,
            'genre': genre,
            'description': desc
        }

        msg = bot.reply_to(message, f"✅ Ma'lumotlar saqlandi!\n\nEndi '{title}' uchun video faylni yuboring:")
        bot.register_next_step_handler(msg, lambda m: process_movie_file(m, temp_data))

    except Exception as e:
        bot.reply_to(message, f"❌ Xatolik: {str(e)}")



def process_movie_file(message, temp_data):
    if message.content_type == 'video':
        file_id = message.video.file_id

        movies_db[temp_data['code']] = {
            'title': temp_data['title'],
            'year': temp_data['year'],
            'genre': temp_data['genre'],
            'description': temp_data['description'],
            'file_id': file_id,
            'file_url': None
        }

        save_movies(movies_db)

        bot.reply_to(message, f"""
✅ Kino qo‘shildi!

🎬 {temp_data['title']}
🔢 Kod: {temp_data['code']}
📁 File ID: {file_id[:20]}...
        """)

    else:
        bot.reply_to(message, "❌ Iltimos, video fayl yuboring!")



# Kod kiritilganda
@bot.message_handler(func=lambda message: True)
def handle_code(message):
    code = message.text.strip().upper()

    if code in movies_db:
        movie = movies_db[code]

        movie_info = f"""
🎬 Kino topildi!

📌 Nomi: {movie['title']}
📅 Yili: {movie['year']}
🎭 Janr: {movie['genre']}
📝 Tavsif: {movie['description']}
🔢 Kod: {code}
        """

        if movie.get('file_id') or movie.get('file_url'):
            markup = types.InlineKeyboardMarkup()

            download_btn = types.InlineKeyboardButton(
                "📥 Kinoni yuklab olish",
                callback_data=f"download_{code}"
            )

            contact_admin = types.InlineKeyboardButton(
                "👨‍💼 Admin", url="https://t.me/isokjnv"
            )

            markup.add(download_btn)
            markup.add(contact_admin)

            bot.send_message(message.chat.id, movie_info, reply_markup=markup)
        else:
            bot.send_message(message.chat.id, movie_info + "\n⚠️ Video hali yuklanmagan.")

    else:
        bot.reply_to(message, f"❌ Kod topilmadi: {code}\n/list ni yuboring.")



# Yuklab olish tugmasi
@bot.callback_query_handler(func=lambda call: call.data.startswith('download_'))
def handle_download(call):
    code = call.data.split('_')[1]

    if code in movies_db:
        movie = movies_db[code]
        bot.answer_callback_query(call.id, "Yuklab olinmoqda...")

        if movie.get('file_id'):
            bot.send_video(
                call.message.chat.id,
                movie['file_id'],
                caption=f"🎬 {movie['title']} ({movie['year']})"
            )
        elif movie.get('file_url'):
            bot.send_message(call.message.chat.id, f"🔗 Havola:\n{movie['file_url']}")
        else:
            bot.send_message(call.message.chat.id, "❌ Video topilmadi")
    else:
        bot.answer_callback_query(call.id, "❌ Xatolik", show_alert=True)



# Ishga tushirish
if __name__ == '__main__':
    print("Bot ishga tushdi...")
    print(f"Kinolar soni: {len(movies_db)}")
    bot.infinity_polling()
