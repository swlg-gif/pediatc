#!/usr/bin/env python3
import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.database import SessionLocal
from app.models import Parent

def view_parents():
    db = SessionLocal()
    try:
        parents = db.query(Parent).all()
        
        if not parents:
            print("❌ Родители не найдены в базе данных")
            return
        
        print("👥 СПИСОК РОДИТЕЛЕЙ ДЛЯ БОТА:")
        print("=" * 50)
        
        for i, parent in enumerate(parents, 1):
            print(f"{i}. {parent.first_name} {parent.last_name}")
            print(f"   📞 Телефон: {parent.phone}")
            print(f"   🔑 Пароль: {parent.password}")
            print(f"   🔗 ID: {parent.id}")
            print("-" * 30)
            
    except Exception as e:
        print(f"❌ Ошибка: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    view_parents()