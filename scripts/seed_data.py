"""Наполнение базы тестовыми данными (Faker)."""
import random
from datetime import date, timedelta
from decimal import Decimal

from faker import Faker

from src.database import SessionLocal, engine, Base
from src.models import User, Product, Sale, MetricSetting

fake = Faker("ru_RU")
Faker.seed(42)


def seed_users(session, count: int = 10):
    roles = ["director", "manager", "analyst", "admin"]
    users = []
    for _ in range(count):
        users.append(User(
            username=fake.unique.user_name(),
            email=fake.unique.email(),
            password_hash=fake.sha256(),
            role=random.choice(roles),
        ))
    session.add_all(users)
    session.commit()
    return users


def seed_products(session, count: int = 20):
    categories = ["Электроника", "Одежда", "Продукты", "Бытовая химия", "Книги"]
    products = []
    for _ in range(count):
        products.append(Product(
            name=fake.catch_phrase(),
            category=random.choice(categories),
            price=Decimal(str(round(random.uniform(100, 10000), 2))),
        ))
    session.add_all(products)
    session.commit()
    return products


def seed_sales(session, users, products, count: int = 500):
    managers = [u for u in users if u.role in ("manager", "director")]
    start_date = date(2026, 1, 1)
    sales = []
    for _ in range(count):
        sale_date = start_date + timedelta(days=random.randint(0, 180))
        revenue = Decimal(str(round(random.uniform(1000, 100000), 2)))
        cost = (revenue * Decimal(str(round(random.uniform(0.4, 0.9), 2)))).quantize(Decimal("0.01"))
        sales.append(Sale(
            sale_date=sale_date,
            month=sale_date.strftime("%Y-%m"),
            revenue=revenue,
            cost=cost,
            orders_count=random.randint(1, 20),
            manager_id=random.choice(managers).id,
            product_id=random.choice(products).id,
        ))
    session.add_all(sales)
    session.commit()
    return sales


def seed_metric_settings(session):
    metrics = [
        MetricSetting(metric_name="revenue", formula="SUM(revenue)", is_active=True),
        MetricSetting(metric_name="profitability",
                      formula="(revenue - cost) / revenue * 100", is_active=True),
    ]
    session.add_all(metrics)
    session.commit()


if __name__ == "__main__":
    # Идемпотентность: пересоздаём схему перед наполнением,
    # чтобы повторный запуск не падал на UNIQUE constraint.
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)

    session = SessionLocal()
    try:
        users = seed_users(session)
        products = seed_products(session)
        seed_sales(session, users, products)
        seed_metric_settings(session)
        print("Данные успешно добавлены.")
    finally:
        session.close()
