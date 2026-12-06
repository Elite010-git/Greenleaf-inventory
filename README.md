# GreenLeaf Grocers – Inventory & Sales Management System

**Author:** Shubham Jadhav

A Flask + SQLite web application for a small grocery store. It handles products, stock, billing and suppliers, and includes an analytics dashboard built with pandas and matplotlib.

![Owner dashboard](screenshots/02_admin_dashboard.png)

## Features

| Area | What it does |
|---|---|
| **Login & roles** | Passwords are hashed with werkzeug. **Admins** manage products, suppliers and users and can view reports. **Cashiers** can only bill and see their own bills. |
| **Products** | Add, edit and delete products. Search by name, barcode or ID, and filter by category, low stock, out of stock or expiring soon. A product with sales history is deactivated instead of deleted, so old bills stay correct. |
| **Billing** | Add items by barcode scan or a dropdown. The bill applies a percentage discount and computes the total, and saving it deducts stock automatically inside one transaction. You can print the bill or download it as PDF or CSV. |
| **Validation** | The app rejects negative or decimal quantities, invalid dates, negative prices, discounts outside 0–100 % and sales larger than the stock on hand. Errors appear as friendly messages, never as a crash page. |
| **Alerts** | Shows low-stock items (at or below the reorder level) and items expiring within 15 days. Optionally emails a low-stock alert after a sale. |
| **CSV** | Imports products from CSV (upsert by name, with row-level error messages) and exports products and every report to CSV. |
| **Reports** | Daily and monthly sales, top 10 products, category share, slow-moving products, low stock, expiry, sales by cashier and a 7-day forecast. |
| **Charts** | matplotlib charts with a date-range selector and a **Revenue / Quantity** toggle. |
| **KPIs** | Total revenue, average bill value, stock turnover, low-stock item count and top-category share. |

**Bonus features implemented:** 7-day sales forecast, barcode input, email low-stock alerts and Docker deployment.

## Tech stack

Python 3.10+ · Flask · SQLite (`sqlite3`) · pandas · NumPy · matplotlib · ReportLab (PDF bills) · pytest

## Project structure

```
greenleaf-inventory/
├── app/
│   ├── __init__.py        # application factory, error handlers
│   ├── database.py        # SQLite connection, schema init, `flask init-db`
│   ├── schema.sql         # tables, PK/FK, CHECK constraints, indexes
│   ├── models.py          # data access: users, products, suppliers, billing, alerts, CSV
│   ├── reports.py         # pandas analytics, KPIs, forecast, matplotlib charts
│   ├── utils.py           # validation, login/role decorators, CSRF
│   ├── invoice.py         # bill PDF / CSV
│   ├── alerts.py          # optional low-stock email
│   ├── routes/            # blueprints: auth, main, products, billing, reports
│   ├── templates/         # Jinja2 pages
│   └── static/style.css
├── tests/                 # 61 pytest tests (separate temp database per test)
├── docs/                  # ER diagram, project report, test report
├── sample_data/products_import.csv
├── screenshots/
├── seed_data.py           # generates 60 products and ~1,700 sales over 6 months
├── run.py                 # dev server entry point
├── requirements.txt
├── Dockerfile / docker-compose.yml
└── pytest.ini
```

## Setup

```bash
git clone <your-repo-url>
cd greenleaf-inventory
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt

python seed_data.py                # creates instance/greenleaf.db with sample data
python run.py                      # http://127.0.0.1:5000
```

`run.py` also seeds the database automatically if it doesn't exist yet.

**Demo logins**

| Role | Username | Password |
|---|---|---|
| Admin | `admin` | `admin123` |
| Cashier | `cashier1` / `cashier2` | `cashier123` |

### Run the tests

```bash
python -m pytest -v
```

### Docker

```bash
docker compose up --build          # http://localhost:8000
```

### Configuration (environment variables)

| Variable | Default | Purpose |
|---|---|---|
| `SECRET_KEY` | `dev-change-me` | Flask session key. Set this in production. |
| `GREENLEAF_DB` | `instance/greenleaf.db` | Path to the SQLite database. |
| `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASSWORD`, `SMTP_FROM` | – | Settings for low-stock email alerts. |
| `LOW_STOCK_EMAIL_TO` | – | Address that receives low-stock alerts. Alerts are off unless this and `SMTP_HOST` are set. |

## Database design

![ER diagram](docs/er_diagram.png)

The schema is in 3NF: no repeating groups; every non-key column depends on the whole key; there are no transitive dependencies. Cashier details live in `users`, supplier details in `suppliers`, and each bill line references the product instead of copying its name. `sale_items.price` stores the unit price *at the time of sale*, so later price changes don't rewrite old bills. `CHECK` constraints enforce non-negative prices and stock and positive quantities at the database level too.

## Analytics (pandas)

| Report | Method |
|---|---|
| Daily / monthly revenue | Group bills by date / month; monthly includes % growth. |
| Top 10 products | Group sale items by product, sorted by revenue or quantity. |
| Category share | Each category's % of revenue or quantity. Bill discounts are spread across their lines, so category totals add up exactly to the bill totals. |
| Slow-moving | Active products with ≤ 5 units sold in the last 30 days, with the stock value tied up in them. |
| Stock turnover | Units sold ÷ average units on hand, where average = closing stock + units sold ÷ 2. Also shows days of stock cover. |
| 7-day forecast | Linear trend over the last 8 weeks × a day-of-week seasonality index. |

## Screenshots

| | |
|---|---|
| ![Login](screenshots/01_login.png) | ![Products](screenshots/03_products.png) |
| Login | Product management with search and filters |
| ![Billing](screenshots/05_billing.png) | ![Bill](screenshots/06_bill.png) |
| Billing with barcode input and discount | Saved bill (print / PDF / CSV) |
| ![Reports](screenshots/08_reports_quantity_view.png) | ![Cashier](screenshots/09_cashier_dashboard.png) |
| Reports – quantity view | Cashier dashboard |

The full reports page is in [`screenshots/07_reports.png`](screenshots/07_reports.png).

## Documentation

- [Research paper (PDF)](docs/Research_Paper.pdf)
- [Project report](docs/PROJECT_REPORT.md): design, challenges, learnings
- [Test report](docs/TEST_REPORT.md)

## Author

**Shubham Jadhav**
Python Developer Project: Inventory & Sales Management System with Analytics Dashboard

## License

Released under the MIT License. See [LICENSE](LICENSE).
