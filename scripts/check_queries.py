from src.database import SessionLocal
from src.queries import (
    get_sales_by_month,
    get_total_revenue,
    get_sales_with_manager_and_product,
    get_kpi_dashboard,
)

session = SessionLocal()
try:
    month = "2026-01"
    print(f"== Продажи за {month} ==")
    print("Количество записей:", len(get_sales_by_month(session, month)))
    print("Суммарная выручка:", get_total_revenue(session, month))
    print("\n== Продажи с менеджером и товаром (первые 5) ==")
    for row in get_sales_with_manager_and_product(session, month)[:5]:
        print(row)
    print("\n== KPI дашборд ==")
    for k, v in get_kpi_dashboard(session, month).items():
        print(f"{k}: {v}")
finally:
    session.close()
