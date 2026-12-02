# Схема базы данных проекта «Business Metrics Analyzer»

Документ описывает логическую (ER) и реляционную схему БД,
построенную по требованиям `docs/business_requirements.md` и User Stories.

## 1. Сущности и атрибуты

| Сущность | Атрибут | Тип | Ограничения | Описание |
|---|---|---|---|---|
| **User** | id | Integer | PK, autoincrement | Идентификатор пользователя |
| User | username | String(50) | unique, not null | Логин |
| User | email | String(100) | unique, not null | Электронная почта |
| User | password_hash | String(255) | not null | Хэш пароля |
| User | role | String(20) | not null | director / manager / analyst / admin |
| User | created_at | DateTime | not null, default now() | Дата создания записи |
| **Product** | id | Integer | PK, autoincrement | Идентификатор товара |
| Product | name | String(100) | not null | Наименование |
| Product | category | String(50) | not null, index | Категория |
| Product | price | Numeric(10,2) | not null, >= 0 | Цена |
| **Sale** | id | Integer | PK, autoincrement | Идентификатор продажи |
| Sale | sale_date | Date | not null | Дата продажи |
| Sale | month | String(7) | not null, index | Период `YYYY-MM` |
| Sale | revenue | Numeric(12,2) | not null, >= 0 | Выручка |
| Sale | cost | Numeric(12,2) | not null, >= 0 | Себестоимость |
| Sale | orders_count | Integer | not null, default 1, >= 1 | Кол-во заказов |
| Sale | product_id | Integer | FK -> products.id, not null | Товар |
| Sale | manager_id | Integer | FK -> users.id, not null | Менеджер |
| **Kpi** | id | Integer | PK, autoincrement | Идентификатор записи |
| Kpi | period | String(7) | not null, index | Период `YYYY-MM` |
| Kpi | metric_name | String(50) | FK -> metric_settings.metric_name, not null | Метрика |
| Kpi | value | Numeric(12,4) | not null | Значение |
| Kpi | calculated_at | DateTime | not null, default now() | Момент расчёта |
| Kpi | — | — | UNIQUE(period, metric_name) | Одна метрика на период |
| **Report** | id | Integer | PK, autoincrement | Идентификатор отчёта |
| Report | report_type | String(30) | not null | sales / kpi / ... |
| Report | period | String(7) | not null | Период |
| Report | file_path | String(255) | not null | Путь к файлу |
| Report | created_by | Integer | FK -> users.id, not null | Автор |
| Report | created_at | DateTime | not null, default now() | Дата генерации |
| **MetricSetting** | id | Integer | PK, autoincrement | Идентификатор настройки |
| MetricSetting | metric_name | String(50) | unique, not null | Метрика |
| MetricSetting | formula | Text | not null | Формула |
| MetricSetting | is_active | Boolean | not null, default true | Активна |

## 2. Связи и кардинальность

| Связь | Тип | Реализация |
|---|---|---|
| User -> Sale | 1:N | `sales.manager_id -> users.id` |
| Product -> Sale | 1:N | `sales.product_id -> products.id` |
| User -> Report | 1:N | `reports.created_by -> users.id` |
| MetricSetting -> Kpi | 1:N | `kpi.metric_name -> metric_settings.metric_name` |

Бизнес-правила:
- один менеджер — много продаж;
- один товар — во многих продажах;
- KPI рассчитываются за период и кэшируются (UNIQUE(period, metric_name));
- отчёт всегда ссылается на создавшего пользователя.

## 3. Проверка на 3НФ

**1НФ.** Все атрибуты атомарны, у каждой таблицы есть PK, составных
атрибутов нет.

**2НФ.** Частичных зависимостей нет: все неключевые атрибуты зависят
от полного PK. Единственный составной уникальный ключ
`UNIQUE(period, metric_name)` в `kpi` частичных зависимостей не
порождает — других неключевых атрибутов, кроме `value` и
`calculated_at`, в таблице нет.

**3НФ.** Транзитивных зависимостей нет, за исключением осознанной
денормализации:
- `sales.month` — производная от `sales.sale_date`. Оставлено
  намеренно: быстрый `GROUP BY` и индекс для агрегатов KPI без
  функций над датой. Значение контролируется бизнес-логикой/seed.
- `products.category` — строка, а не FK: у категории пока нет
  собственных атрибутов. При их появлении будет вынесена в
  отдельную таблицу `categories` отдельной миграцией.

## 4. ER-диаграмма

- Исходник: `docs/database/er_diagram.puml`
- Рендер: `docs/database/er_diagram.png`
