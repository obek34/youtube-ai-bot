from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)
from youtube_api import (
    get_channel_info,
    get_growth_analysis,
    get_channel_check,
    get_last_video_analysis,
)

import base64

from openai import OpenAI

from config import (
    TELEGRAM_TOKEN,
    OPENAI_API_KEY,
)

from prompts import (
    SYSTEM_PROMPT,
    IDEA_PROMPT,
    VIRAL_PROMPT,
    ADVISOR_PROMPT,
    VIDEO_ANALYSIS_PROMPT,
)

client = OpenAI(api_key=OPENAI_API_KEY)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):

    mesaj = """
🤖 Talashbek AI

YouTube Asistanına Hoş Geldin.

📋 Komutlar

💡 /fikir
Yeni video fikri üretir.

🔥 /viralfikir
Viral olabilecek içerik önerir.

📊 /kanal
Kanal istatistiklerini gösterir.

🤖 /danisman
Son 28 ve 7 günü analiz eder.

🔍 /eksik
Kanalının büyümesini engelleyen eksikleri gösterir.

🎬 /videoanaliz
Son yüklenen videonu analiz eder.

🖼 Fotoğraf Gönder
Thumbnail veya görsel analiz eder.

━━━━━━━━━━━━━━

🚀 Yeni komutlar yakında eklenecek.
"""

    await update.message.reply_text(mesaj)


async def photo(update: Update, context: ContextTypes.DEFAULT_TYPE):

    await update.message.reply_text(
        "📷 Fotoğraf alındı.\n🤖 Analiz ediliyor..."
    )

    photo = update.message.photo[-1]

    telegram_file = await context.bot.get_file(photo.file_id)

    image_bytes = await telegram_file.download_as_bytearray()

    image_base64 = base64.b64encode(image_bytes).decode("utf-8")

    await update.message.reply_text(
        "🤖 Yapay zeka analiz ediyor..."
    )

    response = client.responses.create(
        model="gpt-4.1-mini",
        input=[
            {
                "role": "user",
                "content": [
                    {
                        "type": "input_text",
                        "text": SYSTEM_PROMPT,
                    },
                    {
                        "type": "input_image",
                        "image_url": f"data:image/jpeg;base64,{image_base64}",
                    },
                ],
            }
        ],
    )

    await update.message.reply_text(
        response.output_text
    )

async def fikir(update: Update, context: ContextTypes.DEFAULT_TYPE):

    await update.message.reply_text("💡 Sana 3 yeni fikir düşünüyorum...")

    response = client.responses.create(
        model="gpt-4.1-mini",
        input=IDEA_PROMPT,
    )

    await update.message.reply_text(response.output_text)

    await update.message.reply_text(
        "Beğenmediysen tekrar /fikir yazarak 3 yeni fikir alabilirsin. 🚀"
    )

async def viralfikir(update: Update, context: ContextTypes.DEFAULT_TYPE):

    await update.message.reply_text(
        "🔥 Bugünün en güçlü viral fikri hazırlanıyor..."
    )

    response = client.responses.create(
        model="gpt-4.1-mini",
        input=VIRAL_PROMPT,
    )

    await update.message.reply_text(response.output_text)


async def kanal(update: Update, context: ContextTypes.DEFAULT_TYPE):

    info = get_channel_info()

    mesaj = f"""
📊 Kanal Bilgileri

👤 Kanal
{info['title']}

👥 Aboneler
{info['subscribers']}

🎬 Video Sayısı
{info['videos']}

👀 Toplam Görüntülenme
{info['views']}
"""

    await update.message.reply_text(mesaj)

async def eksik(update: Update, context: ContextTypes.DEFAULT_TYPE):

    data = get_channel_check()

    mesaj = f"""
🔍 Kanal Kontrolü

👤 Profil Fotoğrafı : {"✅ Var" if data["profile"] else "❌ Yok"}

📝 Kanal Açıklaması : {"✅ Var" if data["description"] else "❌ Yok"}

🌍 Ülke : {data["country"]}

🏷 Kanal Anahtar Kelimeleri : {"✅ Var" if data["keywords"] else "❌ Yok"}

📂 Oynatma Listeleri : {data["playlists"]}

🎬 Toplam Video : {data["videos"]}
"""

    await update.message.reply_text(mesaj)


async def videoanaliz(update: Update, context: ContextTypes.DEFAULT_TYPE):

    await update.message.reply_text("🎬 Son video analiz ediliyor...")

    video = get_last_video_analysis()

    prompt = f"""
{VIDEO_ANALYSIS_PROMPT}

Başlık:
{video['title']}

Açıklama:
{video['description']}

İzlenme:
{video['views']}

Beğeni:
{video['likes']}

Yorum:
{video['comments']}

Beğeni Oranı:
{video['like_rate']}%

Yorum Oranı:
{video['comment_rate']}%
"""

    response = client.responses.create(
        model="gpt-4.1-mini",
        input=prompt,
    )

    mesaj = f"""
🎬 Son Video Analizi

📝 Başlık
{video['title']}

📊 Performans

👀 {video['views']}
❤️ {video['likes']} (%{video['like_rate']})
💬 {video['comments']} (%{video['comment_rate']})

🕒 Yayınlandı
{video['age']}

━━━━━━━━━━━━━━

{response.output_text}
"""

    await update.message.reply_text(mesaj)


async def danisman(update: Update, context: ContextTypes.DEFAULT_TYPE):

    await update.message.reply_text("🤖 Kanalın analiz ediliyor...")

    analysis = get_growth_analysis()
    stats = analysis["stats"]

    prompt = f"""
{ADVISOR_PROMPT}

Son 28 Gün
İzlenme: {stats['28']['views']}
Net Abone: {stats['28']['subs_gained'] - stats['28']['subs_lost']}
Beğeni: {stats['28']['likes']}
Yorum: {stats['28']['comments']}

Son 7 Gün
İzlenme: {stats['7']['views']}
Net Abone: {stats['7']['subs_gained'] - stats['7']['subs_lost']}
Beğeni: {stats['7']['likes']}
Yorum: {stats['7']['comments']}

Trend: {analysis['trend']}
28 Günlük Ortalama: {analysis['avg28']}
7 Günlük Ortalama: {analysis['avg7']}

Sadece 3 maddelik kısa değerlendirme yap.
Tavsiye verme.
İstatistiksel konuş.
"""

    response = client.responses.create(
        model="gpt-4.1-mini",
        input=prompt,
    )

    mesaj = f"""
🤖 YouTube Danışmanı

📊 Son 28 Gün
👀 {stats['28']['views']}
👥 +{stats['28']['subs_gained'] - stats['28']['subs_lost']}
❤️ {stats['28']['likes']}
💬 {stats['28']['comments']}
⏱️ {stats['28']['watch_minutes']} dk

📈 Son 7 Gün
👀 {stats['7']['views']}
👥 +{stats['7']['subs_gained'] - stats['7']['subs_lost']}
❤️ {stats['7']['likes']}
💬 {stats['7']['comments']}
⏱️ {stats['28']['watch_minutes']} dk

━━━━━━━━━━━━━━

{response.output_text}
"""

    await update.message.reply_text(mesaj)

app = Application.builder().token(TELEGRAM_TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("fikir", fikir))
app.add_handler(CommandHandler("viralfikir", viralfikir))
app.add_handler(CommandHandler("kanal", kanal))
app.add_handler(CommandHandler("danisman", danisman))
app.add_handler(CommandHandler("eksik", eksik))
app.add_handler(CommandHandler("videoanaliz", videoanaliz))

app.add_handler(
    MessageHandler(
        filters.PHOTO | filters.Document.IMAGE,
        photo,
    )
)

print("✅ Bot çalışıyor...")

app.run_polling()

