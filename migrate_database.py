#!/usr/bin/env python3
import sys
import os

# Добавляем путь к проекту
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.database import engine, SessionLocal
from sqlalchemy import text

def migrate_database():
    print("🔄 Выполнение миграции базы данных...")
    
    db = SessionLocal()
    try:
        # Добавляем столбец updated_at в таблицу patients, если его нет
        db.execute(text("""
            ALTER TABLE patients 
            ADD COLUMN IF NOT EXISTS updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        """))
        
        # Создаем новые таблицы, если они не существуют
        db.execute(text("""
            CREATE TABLE IF NOT EXISTS patient_notes (
                id SERIAL PRIMARY KEY,
                patient_id INTEGER REFERENCES patients(id),
                note_text TEXT NOT NULL,
                author VARCHAR(100) DEFAULT 'doctor',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """))
        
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
        
        db.execute(text("""
            CREATE TABLE IF NOT EXISTS patient_tags (
                id SERIAL PRIMARY KEY,
                name VARCHAR(50) NOT NULL,
                color VARCHAR(7) DEFAULT '#3b82f6',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """))
        
        db.execute(text("""
            CREATE TABLE IF NOT EXISTS patient_tag_associations (
                id SERIAL PRIMARY KEY,
                patient_id INTEGER REFERENCES patients(id),
                tag_id INTEGER REFERENCES patient_tags(id),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """))
        
        # Обновляем существующие записи, устанавливая updated_at
        db.execute(text("UPDATE patients SET updated_at = created_at WHERE updated_at IS NULL"))
        
        db.commit()
        print("✅ Миграция базы данных завершена успешно!")
        
    except Exception as e:
        db.rollback()
        print(f"❌ Ошибка миграции: {e}")
        raise
    finally:
        db.close()

if __name__ == "__main__":
    migrate_database()