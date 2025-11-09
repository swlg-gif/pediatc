from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.models import Base
import os
from dotenv import load_dotenv

load_dotenv()

# Принудительно используем PostgreSQL URL
DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    # Если не установлен, используем PostgreSQL по умолчанию
    DATABASE_URL = "postgresql://pediatric_user:intb958@localhost/pediatric_crm"

print(f"🔗 Подключение к: {DATABASE_URL}")

engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    pool_recycle=300,
    echo=False
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def create_tables():
    """Создает таблицы, если они не существуют"""
    try:
        Base.metadata.create_all(bind=engine)
        print("✅ Таблицы успешно созданы")
    except Exception as e:
        print(f"❌ Ошибка создания таблиц: {e}")
        raise