#!/usr/bin/env python3
import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.database import engine, SessionLocal
from sqlalchemy import text

def migrate_postgresql():
    print("🔄 Выполнение миграции для PostgreSQL...")
    
    db = SessionLocal()
    try:
        # Проверяем, есть ли столбец updated_at
        result = db.execute(text("""
            SELECT column_name 
            FROM information_schema.columns 
            WHERE table_name='patients' AND column_name='updated_at'
        """))
        
        if result.fetchone() is None:
            # Добавляем столбец updated_at
            db.execute(text("""
                ALTER TABLE patients 
                ADD COLUMN updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            """))
            print("✅ Столбец updated_at добавлен")
        
        # Создаем таблицу patient_notes
        db.execute(text("""
            CREATE TABLE IF NOT EXISTS patient_notes (
                id SERIAL PRIMARY KEY,
                patient_id INTEGER REFERENCES patients(id),
                note_text TEXT NOT NULL,
                author VARCHAR(100) DEFAULT 'doctor',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """))
        print("✅ Таблица patient_notes создана")
        
        # Создаем таблицу patient_reminders
        db.execute(text("""
            CREATE TABLE IF NOT EXISTS patient_reminders (
                id SERIAL PRIMARY KEY,
                patient_id INTEGER REFERENCES patients(id),
                reminder_text TEXT NOT NULL,
                reminder_date DATE NOT NULL,
                reminder_time TIME,
                is_completed BOOLEAN DEFAULT FALSE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """))
        print("✅ Таблица patient_reminders создана")
        
        # Создаем таблицу patient_tags
        db.execute(text("""
            CREATE TABLE IF NOT EXISTS patient_tags (
                id SERIAL PRIMARY KEY,
                name VARCHAR(50) NOT NULL,
                color VARCHAR(7) DEFAULT '#3b82f6',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """))
        print("✅ Таблица patient_tags создана")
        
        # Создаем таблицу patient_tag_associations
        db.execute(text("""
            CREATE TABLE IF NOT EXISTS patient_tag_associations (
                id SERIAL PRIMARY KEY,
                patient_id INTEGER REFERENCES patients(id),
                tag_id INTEGER REFERENCES patient_tags(id),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """))
        print("✅ Таблица patient_tag_associations создана")
        
        # Добавляем стандартные теги
        default_tags = [
            ("Часто болеющий", "#ef4444"),
            ("Аллергик", "#f59e0b"),
            ("Спортсмен", "#10b981"),
            ("Грудничок", "#3b82f6"),
            ("Астматик", "#8b5cf6"),
            ("Диабет", "#ec4899"),
            ("Недоношенный", "#6366f1")
        ]
        
        for tag_name, color in default_tags:
            # Проверяем, существует ли тег
            result = db.execute(
                text("SELECT id FROM patient_tags WHERE name = :name"),
                {"name": tag_name}
            )
            if result.fetchone() is None:
                db.execute(
                    text("INSERT INTO patient_tags (name, color) VALUES (:name, :color)"),
                    {"name": tag_name, "color": color}
                )
                print(f"✅ Тег '{tag_name}' добавлен")
        
        db.commit()
        print("🎉 Миграция PostgreSQL завершена успешно!")
        
    except Exception as e:
        db.rollback()
        print(f"❌ Ошибка миграции: {e}")
        raise
    finally:
        db.close()

if __name__ == "__main__":
    migrate_postgresql()