"""Очистка базы данных перед повторным наполнением."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # добавляем корень проекта

from src.database import engine, Base


def reset_db():
    print("⚠️ Удаляем таблицы...")
    Base.metadata.drop_all(bind=engine)
    print("✨ Создаём пустые таблицы заново...")
    Base.metadata.create_all(bind=engine)
    print("🧹 База очищена и готова к наполнению.")


if __name__ == "__main__":
    reset_db()