#!/bin/bash

echo "🚀 Запуск системы Кабинет доктора Попова"

# Активируем виртуальное окружение
if [ -d "venv" ]; then
    echo "🔧 Активация виртуального окружения..."
    source venv/bin/activate
else
    echo "❌ Виртуальное окружение не найдено"
    exit 1
fi

# Проверяем переменные окружения
if [ -z "$BOT_TOKEN" ]; then
    echo "❌ BOT_TOKEN не установлен"
    exit 1
fi

if [ -z "$DATABASE_URL" ]; then
    echo "❌ DATABASE_URL не установлен"
    exit 1
fi

# Инициализируем базу данных
echo "🗄️ Инициализация базы данных..."
python init_database.py

# Запускаем веб-сервер
echo "🌐 Запуск веб-сервера..."
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload &

# Запускаем бота
echo "🤖 Запуск Telegram бота..."
python run_bot.py &

echo "✅ Система запущена!"
echo "📊 Веб-интерфейс: http://localhost:8000"
echo "🤖 Бот: запущен и готов к работе"

# Ждем завершения процессов
wait