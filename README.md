# Transcription System

Система для транскрипции аудио файлов с использованием различных методов и интерфейсов.

## Структура проекта

- `telegram-bot/` - Telegram бот для транскрипции аудио
- `web-api/` - REST API для транскрипции
- `web-frontend/` - Веб-интерфейс для загрузки и транскрипции аудио
- `models/` - Модели для транскрипции
- `logs/` - Логи системы
- `test-audio/` - Тестовые аудио файлы

## Установка и запуск

### 1. Установка зависимостей

```bash
# Активация виртуального окружения
venv\Scripts\activate

# Установка зависимостей для Telegram бота
cd telegram-bot
pip install -r requirements.txt

# Установка зависимостей для Web API
cd ../web-api
pip install -r requirements.txt

# Установка зависимостей для веб-интерфейса
cd ../web-frontend/transcription-app
npm install
```

### 2. Запуск системы

```bash
# Запуск всей системы
START_SYSTEM.bat
```

Или запуск отдельных компонентов:

```bash
# Telegram бот
cd telegram-bot
python telegram_bot.py

# Web API
cd web-api
python main.py

# Web Frontend
cd web-frontend/transcription-app
npm start
```

## Использование

### Telegram Bot
Отправьте аудио файл боту для получения транскрипции.

### Web Interface
Откройте веб-интерфейс в браузере и загрузите аудио файл для транскрипции.

### API
Используйте REST API для программного доступа к функции транскрипции.

## Технологии

- Python
- FastAPI
- React
- Telegram Bot API
- Whisper (OpenAI)
- Faster Whisper
