"""Наполнение базы тестовыми данными."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # добавляем корень проекта

import random
from datetime import date, timedelta
from decimal import Decimal

from faker import Faker
from sqlalchemy.orm import Session

from src.database import SessionLocal, engine, Base
from src.models import User, Product, Sale, MetricSetting
import random
from datetime import date, timedelta
from decimal import Decimal

from faker import Faker
from sqlalchemy.orm import Session

from src.database import SessionLocal, engine, Base
from src.models import User, Product, Sale, MetricSetting

fake = Faker("ru_RU")
Faker.seed(42)


def seed_users(session: Session, count: int = 10) -> list[User]:
    users = []
    roles = ["director", "manager", "analyst", "admin"]
    for _ in range(count):
        user = User(
            username=fake.unique.user_name(),
            email=fake.unique.email(),
            password_hash=fake.sha256(),
            role=random.choice(roles),
        )
        users.append(user)
    session.add_all(users)
    session.commit()
    return users


def seed_products(session: Session, count: int = 20) -> list[Product]:
    categories = ["Электроника", "Одежда", "Продукты", "Бытовая химия", "Книги"]
    products = []
    for _ in range(count):
        product = Product(
            name=fake.catch_phrase(),
            category=random.choice(categories),
            price=Decimal(str(round(random.uniform(100, 10000), 2))),
        )
        products.append(product)
    session.add_all(products)
    session.commit()
    return products


def seed_metric_settings(session: Session) -> None:
    metrics = [
        MetricSetting(metric_name="revenue", formula="SUM(revenue)", is_active=True),
        MetricSetting(metric_name="profitability", formula="(revenue - cost) / revenue * 100", is_active=True),
        MetricSetting(metric_name="avg_check", formula="revenue / orders_count", is_active=True),
        MetricSetting(metric_name="conversion", formula="orders_count / visits * 100", is_active=False),
    ]
    session.add_all(metrics)
    session.commit()


def seed_sales(
    session: Session, users: list[User], products: list[Product], count: int = 500
) -> list[Sale]:
    managers = [u for u in users if u.role in ("manager", "director")]
    sales = []
    start_date = date(2026, 1, 1)

    for _ in range(count):
        sale_date = start_date + timedelta(days=random.randint(0, 180))
        revenue = Decimal(str(round(random.uniform(1000, 100000), 2)))
        cost = (revenue * Decimal(str(round(random.uniform(0.4, 0.9), 2)))).quantize(Decimal("0.01"))

        sale = Sale(
            sale_date=sale_date,
            month=sale_date.strftime("%Y-%m"),
            revenue=revenue,
            cost=cost,
            orders_count=random.randint(1, 20),
            manager_id=random.choice(managers).id,
            product_id=random.choice(products).id,
        )
        sales.append(sale)

    session.add_all(sales)
    session.commit()
    return sales


def main() -> None:
    Base.metadata.create_all(bind=engine)
    session = SessionLocal()
    try:
        users = seed_users(session, count=10)
        products = seed_products(session, count=20)
        seed_metric_settings(session)
        sales = seed_sales(session, users, products, count=500)
        print(f"✅ Создано: пользователей – {len(users)}, товаров – {len(products)}, продаж – {len(sales)}")
    finally:
        session.close()


if __name__ == "__main__":
    main()