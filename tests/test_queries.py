import pytest
from datetime import date
from decimal import Decimal
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from src.database import Base
from src.models import User, Product, Sale
from src.queries import get_total_revenue, get_sales_by_month


@pytest.fixture
def session():
    """Фикстура для создания изолированной сессии БД в памяти для каждого теста."""
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    session = Session()

    yield session

    session.close()
    Base.metadata.drop_all(engine)


def test_get_total_revenue(session):
    manager = User(username="mgr1", email="mgr1@example.com", password_hash="x", role="manager")
    product = Product(name="Товар 1", category="Категория A", price=Decimal("100.00"))
    session.add_all([manager, product])
    session.commit()

    session.add(Sale(
        sale_date=date(2026, 1, 15),
        month="2026-01",
        revenue=Decimal("1000.00"),
        cost=Decimal("700.00"),
        orders_count=5,
        manager_id=manager.id,
        product_id=product.id,
    ))
    session.commit()

    assert get_total_revenue(session, "2026-01") == Decimal("1000.00")
    assert get_total_revenue(session, "2026-02") == Decimal("0.00")


def test_get_sales_by_month(session):
    manager = User(username="mgr2", email="mgr2@example.com", password_hash="x", role="manager")
    product = Product(name="Товар 2", category="Категория B", price=Decimal("200.00"))
    session.add_all([manager, product])
    session.commit()

    session.add(Sale(
        sale_date=date(2026, 2, 10),
        month="2026-02",
        revenue=Decimal("2000.00"),
        cost=Decimal("1000.00"),
        orders_count=2,
        manager_id=manager.id,
        product_id=product.id,
    ))
    session.commit()

    sales = get_sales_by_month(session, "2026-02")
    assert len(sales) == 1
    assert sales[0].revenue == Decimal("2000.00")