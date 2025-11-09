#!/usr/bin/env python3
import sys
import os

# Добавляем путь к проекту
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.database import create_tables, init_default_data

if __name__ == "__main__":
    print("🗄️ Инициализация базы данных PostgreSQL...")
    
    try:
        # Создаем таблицы
        create_tables()
        
        # Инициализируем начальные данные
        init_default_data()
        
        print("🎉 База данных готова к работе!")
        
    except Exception as e:
        print(f"❌ Ошибка инициализации: {e}")
        sys.exit(1)