#!/usr/bin/env python3
import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.database import SessionLocal
from sqlalchemy import text

def simple_migration():
    print("🔄 Простая миграция базы данных...")
    
    db = SessionLocal()
    try:
        # Проверяем и добавляем недостающие столбцы
        commands = [
            # Добавляем updated_at если его нет
            "ALTER TABLE patients ADD COLUMN IF NOT EXISTS updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP",
            
            # Создаем таблицу parent_children если ее нет
            """CREATE TABLE IF NOT EXISTS parent_children (
                id SERIAL PRIMARY KEY,
                parent_id INTEGER REFERENCES parents(id),
                patient_id INTEGER REFERENCES patients(id),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )""",
        ]
        
        for cmd in commands:
            try:
                db.execute(text(cmd))
                print(f"✅ Выполнено: {cmd[:50]}...")
            except Exception as e:
                print(f"⚠️ Ошибка в команде: {e}")
        
        db.commit()
        print("✅ Миграция завершена!")
        
    except Exception as e:
        db.rollback()
        print(f"❌ Ошибка миграции: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    simple_migration()