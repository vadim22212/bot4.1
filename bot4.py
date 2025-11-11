import logging
import os
from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

BOT_TOKEN = "8530651529:AAFm1jYh_dLR3cAKZyL5EPcaShnuGqYhCVs"
CHANNEL_ID = -1003324438705  # ID вашего канала

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

os.makedirs("downloads", exist_ok=True)

user_data = {}


# Команда /start
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.message.chat.id
    if chat_id not in user_data:
        user_data[chat_id] = {"text": "", "media_files": []}
    await update.message.reply_text(
        "Здравствуйте! 👋 Напишите текст заявки (фамилия, имя, город, вид и т.д.) 🎵\n"
        "После этого отправляйте файлы. Когда все файлы будут готовы, напишите 'Готово'."
    )


# Обработка сообщений и файлов
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.message.chat.id
    if chat_id not in user_data:
        user_data[chat_id] = {"text": "", "media_files": []}
    data = user_data[chat_id]

    # Данные пользователя
    user = update.message.from_user
    username = f"@{user.username}" if user.username else f"{user.first_name} {user.last_name or ''}"

    # === Текст ===
    if update.message.text:
        text = update.message.text.strip().lower()
        if text == "готово":
            if not data["text"]:
                await update.message.reply_text("Сначала отправьте текст заявки.")
                return
            if not data["media_files"]:
                await update.message.reply_text("Нет файлов для отправки.")
                return

            caption = f"🆕 Новая заявка от {username}\n📋 Текст заявки:\n{data['text']}"
            await context.bot.send_message(CHANNEL_ID, caption)

            for media_type, path, filename in data["media_files"]:
                with open(path, 'rb') as f:
                    if media_type == "audio":
                        await context.bot.send_audio(CHANNEL_ID, audio=f, filename=filename)
                    elif media_type == "video":
                        await context.bot.send_video(CHANNEL_ID, video=f)

            await update.message.reply_text("Все файлы отправлены в канал! ✅")
            data["text"] = ""
            data["media_files"] = []

        else:
            data["text"] = update.message.text
            await update.message.reply_text("Текст сохранён! Теперь отправляйте файлы.")

    # === Медиа ===
    elif update.message.audio or update.message.voice or update.message.video:
        media = None
        media_type = None
        file_name = None

        if update.message.audio:
            media = update.message.audio
            media_type = "audio"
            file_name = media.file_name or f"audio_{media.file_id}.mp3"

        elif update.message.voice:
            # Сохраняем voice как обычное аудио с уникальным именем
            media = update.message.voice
            media_type = "audio"
            file_name = f"voice_{media.file_id}.ogg"

        elif update.message.video:
            media = update.message.video
            media_type = "video"
            file_name = f"video_{media.file_id}.mp4"

        if media:
            file = await media.get_file()
            file_path = os.path.join("downloads", file_name)
            await file.download_to_drive(file_path)
            data["media_files"].append((media_type, file_path, file_name))
            await update.message.reply_text(f"Файл **{file_name}** сохранён! Отправьте следующий или напишите 'Готово'.")


if __name__ == "__main__":
    app = ApplicationBuilder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler('start', start))
    app.add_handler(MessageHandler(filters.TEXT | filters.AUDIO | filters.VOICE | filters.VIDEO, handle_message))

    print("Бот запущен...")
    app.run_polling()
