import os
import sys
import logging
import tempfile
import aiohttp
from pathlib import Path

from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Константы
BOT_TOKEN = "7824271434:AAGMt8TDuiCp07KqbzmnvZLVrKLa4VntKKA"
API_URL = "http://localhost:8000"

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Команда /start"""
    welcome_text = """
 <b>Ассалому алейкум! Привет!</b>

Я бот для транскрипции аудио на узбекском и русском языках.

<b>Что я умею:</b>
 Перевожу голосовые сообщения в текст
 Поддерживаю узбекский, русский и английский
 Понимаю смешанную речь

<b>Как использовать:</b>
1. Отправьте голосовое сообщение 
2. Или аудиофайл 
3. Получите текст за несколько секунд

<b>Команды:</b>
/start - Начать работу
/help - Помощь
/status - Проверить статус системы
"""
    await update.message.reply_text(welcome_text, parse_mode='HTML')
    logger.info(f"Пользователь {update.effective_user.id} запустил бота")

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Команда /help"""
    help_text = """
 <b>Помощь по использованию</b>

<b>Поддерживаемые форматы:</b>
 Голосовые сообщения Telegram
 Аудиофайлы: MP3, WAV, OGG, M4A
 Максимальный размер: 50 МБ

<b>Языки:</b>
 Узбекский
 Русский
 Английский
 Смешанная речь

<b>Советы:</b>
 Говорите четко
 Минимизируйте фоновый шум
 Делайте паузы между фразами
"""
    await update.message.reply_text(help_text, parse_mode='HTML')

async def status_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Проверка статуса системы"""
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(f"{API_URL}/health") as response:
                if response.status == 200:
                    data = await response.json()
                    status_text = f"""
 <b>Статус системы</b>

API: Работает
Whisper: {'Загружен' if data.get('whisper_loaded') else 'Тестовый режим'}
Адрес: {API_URL}
"""
                else:
                    status_text = " API сервер не отвечает"
    except:
        status_text = f" Не могу подключиться к API на {API_URL}"
    
    await update.message.reply_text(status_text, parse_mode='HTML')

async def handle_voice(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка голосовых сообщений"""
    await update.message.reply_text(" Получил голосовое сообщение\n Транскрибирую...")
    
    try:
        # Получение файла
        voice = update.message.voice
        file = await context.bot.get_file(voice.file_id)
        
        # Скачивание во временный файл
        with tempfile.NamedTemporaryFile(suffix=".ogg", delete=False) as tmp_file:
            await file.download_to_drive(tmp_file.name)
            tmp_path = tmp_file.name
        
        # Отправка на API
        async with aiohttp.ClientSession() as session:
            with open(tmp_path, 'rb') as f:
                data = aiohttp.FormData()
                data.add_field('file', f, filename='voice.ogg')
                
                async with session.post(f"{API_URL}/api/transcribe", data=data) as response:
                    if response.status == 200:
                        result = await response.json()
                        if result.get('success'):
                            text = result['result']['text']
                            await update.message.reply_text(f" <b>Транскрипция:</b>\n\n{text}", parse_mode='HTML')
                        else:
                            await update.message.reply_text(" Ошибка транскрипции")
                    else:
                        await update.message.reply_text(f" Ошибка API: {response.status}")
        
        # Удаление временного файла
        os.unlink(tmp_path)
        
    except Exception as e:
        logger.error(f"Ошибка обработки голоса: {e}")
        await update.message.reply_text(f" Ошибка: {str(e)}")

async def handle_audio(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка аудио файлов"""
    audio = update.message.audio
    
    if audio.file_size > 50 * 1024 * 1024:
        await update.message.reply_text(" Файл слишком большой (макс. 50 МБ)")
        return
    
    await update.message.reply_text(f" Получил аудио: {audio.file_name}\n Обрабатываю...")
    
    # Аналогичная обработка как для голоса
    await handle_voice(update, context)

async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка текстовых сообщений"""
    await update.message.reply_text(
        " Отправьте мне голосовое сообщение или аудиофайл для транскрипции\n\n"
        "Используйте /help для справки"
    )

def main():
    """Запуск бота"""
    print("="*60)
    print(" TELEGRAM БОТ ЗАПУСКАЕТСЯ")
    print("="*60)
    print(f" Токен: {BOT_TOKEN[:20]}...")
    print(f" API: {API_URL}")
    print("="*60)
    
    # Создание приложения
    application = Application.builder().token(BOT_TOKEN).build()
    
    # Регистрация обработчиков
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("status", status_command))
    application.add_handler(MessageHandler(filters.VOICE, handle_voice))
    application.add_handler(MessageHandler(filters.AUDIO, handle_audio))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))
    
    print("\n БОТ ЗАПУЩЕН! Проверьте в Telegram\n")
    
    # Запуск
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()
