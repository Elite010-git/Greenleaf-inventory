"""Generate a realistic sample dataset for GreenLeaf Grocers.

Author: Shubham Jadhav

Creates users, 10 suppliers, 60 products and ~1,500 sales (≈5,000 sale items)
over the last 180 days, ending today. Uses Python's `random` module with a
fixed seed so the data is reproducible; uses `faker` for supplier contact
details if it is installed.

Usage:
    python seed_data.py                 # writes instance/greenleaf.db
    python seed_data.py --db path.db --days 120 --seed 7
"""
import argparse
import os
import random
import sys
from datetime import date, datetime, time, timedelta

from werkzeug.security import generate_password_hash

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from app.database import connect, init_schema  # noqa: E402

try:
    from faker import Faker  # optional
except ImportError:  # pragma: no cover
    Faker = None

# name, category, price (INR), popularity weight, shelf life days (None = non-perishable)
PRODUCTS = [
    ("Banana (dozen)", "Fruits", 60, 9, 6), ("Apple Shimla (1 kg)", "Fruits", 180, 6, 20),
    ("Orange Nagpur (1 kg)", "Fruits", 120, 4, 15), ("Pomegranate (1 kg)", "Fruits", 220, 3, 25),
    ("Papaya (1 pc)", "Fruits", 55, 2, 7), ("Grapes Green (500 g)", "Fruits", 90, 3, 8),
    ("Tomato (1 kg)", "Vegetables", 40, 10, 10), ("Onion (1 kg)", "Vegetables", 35, 10, 45),
    ("Potato (1 kg)", "Vegetables", 30, 10, 45), ("Carrot (500 g)", "Vegetables", 35, 4, 18),
    ("Spinach (bunch)", "Vegetables", 25, 4, 4), ("Capsicum Green (500 g)", "Vegetables", 45, 3, 10),
    ("Toned Milk (1 L)", "Dairy", 56, 12, 3), ("Curd (400 g)", "Dairy", 45, 7, 7),
    ("Paneer (200 g)", "Dairy", 90, 5, 8), ("Butter Salted (100 g)", "Dairy", 58, 4, 120),
    ("Cheese Slices (200 g)", "Dairy", 140, 2, 150), ("Ghee (500 ml)", "Dairy", 340, 2, 270),
    ("White Bread (400 g)", "Bakery", 40, 8, 5), ("Brown Bread (400 g)", "Bakery", 50, 4, 5),
    ("Pav (6 pcs)", "Bakery", 30, 3, 3), ("Rusk (300 g)", "Bakery", 60, 2, 120),
    ("Tea Powder (500 g)", "Beverages", 260, 5, 365), ("Instant Coffee (100 g)", "Beverages", 310, 2, 540),
    ("Mango Juice (1 L)", "Beverages", 110, 3, 180), ("Cola (750 ml)", "Beverages", 40, 5, 180),
    ("Mineral Water (1 L)", "Beverages", 20, 8, 365), ("Green Tea (25 bags)", "Beverages", 175, 0.25, 540),
    ("Potato Chips (90 g)", "Snacks", 30, 7, 120), ("Namkeen Mix (400 g)", "Snacks", 95, 4, 150),
    ("Glucose Biscuits (250 g)", "Snacks", 25, 8, 240), ("Cream Biscuits (300 g)", "Snacks", 45, 5, 240),
    ("Dark Chocolate (100 g)", "Snacks", 120, 0.3, 300), ("Roasted Almonds (200 g)", "Snacks", 280, 1, 240),
    ("Basmati Rice (5 kg)", "Staples", 620, 4, None), ("Sona Masoori Rice (10 kg)", "Staples", 650, 3, None),
    ("Wheat Atta (5 kg)", "Staples", 260, 6, 180), ("Toor Dal (1 kg)", "Staples", 160, 6, 365),
    ("Moong Dal (1 kg)", "Staples", 140, 3, 365), ("Sugar (1 kg)", "Staples", 48, 7, None),
    ("Salt Iodised (1 kg)", "Staples", 25, 5, None), ("Sunflower Oil (1 L)", "Staples", 150, 6, 270),
    ("Turmeric Powder (200 g)", "Staples", 60, 2, 540), ("Quinoa (500 g)", "Staples", 290, 0.15, 365),
    ("Bath Soap (4x100 g)", "Personal Care", 150, 4, None), ("Shampoo (340 ml)", "Personal Care", 260, 2, None),
    ("Toothpaste (150 g)", "Personal Care", 105, 4, None), ("Hand Wash (200 ml)", "Personal Care", 99, 2, None),
    ("Face Cream (50 g)", "Personal Care", 220, 0.2, None), ("Hair Oil (300 ml)", "Personal Care", 175, 1.5, None),
    ("Detergent Powder (1 kg)", "Household", 130, 4, None), ("Dishwash Bar (3 pcs)", "Household", 45, 4, None),
    ("Floor Cleaner (1 L)", "Household", 190, 2, None), ("Garbage Bags (30 pcs)", "Household", 99, 1.5, None),
    ("Room Freshener (240 ml)", "Household", 210, 0.2, None), ("Aluminium Foil (9 m)", "Household", 85, 1, None),
    ("Frozen Peas (500 g)", "Frozen", 110, 3, 270), ("Vanilla Ice Cream (700 ml)", "Frozen", 230, 2, 180),
    ("Frozen Paratha (5 pcs)", "Frozen", 120, 1.5, 180), ("Frozen Corn (500 g)", "Frozen", 95, 0, 270),
]

SUPPLIERS = [
    "Coastal Fresh Farms", "Udupi Dairy Co-op", "Karavali Bakers", "Western Ghats Produce",
    "Sri Durga Wholesale", "Mangala Beverages", "Konkan Snacks Pvt Ltd", "HomeCare Distributors",
    "Arctic Frozen Foods", "Nethravathi Traders",
]
CATEGORY_SUPPLIER = {
    "Fruits": [0, 3], "Vegetables": [0, 3], "Dairy": [1], "Bakery": [2], "Beverages": [5, 4],
    "Snacks": [6, 4], "Staples": [4, 9], "Personal Care": [7, 9], "Household": [7], "Frozen": [8],
}

USERS = [("admin", "admin123", "admin"), ("cashier1", "cashier123", "cashier"), ("cashier2", "cashier123", "cashier")]


def random_time(rng):
    # Busier mornings (8-11) and evenings (17-21)
    hour = rng.choices(range(8, 22), weights=[5, 7, 7, 5, 4, 4, 3, 3, 4, 7, 9, 9, 7, 4])[0]
    return time(hour, rng.randint(0, 59), rng.randint(0, 59))


def seed(db_path, days=180, rng_seed=42, verbose=True):
    rng = random.Random(rng_seed)
    fake = Faker("en_IN") if Faker else None
    if fake:
        fake.seed_instance(rng_seed)
    today = date.today()

    os.makedirs(os.path.dirname(os.path.abspath(db_path)), exist_ok=True)
    conn = connect(db_path)
    init_schema(conn)

    # Users
    user_ids = {}
    for username, pwd, role in USERS:
        cur = conn.execute("INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
                           (username, generate_password_hash(pwd), role))
        user_ids[username] = cur.lastrowid

    # Suppliers
    supplier_ids = []
    for i, name in enumerate(SUPPLIERS):
        phone = fake.phone_number() if fake else f"+91 9{rng.randint(100000000, 999999999)}"
        email = f"orders@{name.lower().replace(' ', '').replace('.', '')[:18]}.in"
        cur = conn.execute("INSERT INTO suppliers (name, phone, email) VALUES (?, ?, ?)", (name, phone, email))
        supplier_ids.append(cur.lastrowid)

    # Products (stock set after sales are generated)
    products = []
    for i, (name, cat, price, weight, shelf) in enumerate(PRODUCTS):
        reorder = max(5, int(weight * 3) + 5)
        sup = supplier_ids[rng.choice(CATEGORY_SUPPLIER[cat])]
        barcode = f"890{1000000000 + i * 7919:010d}"
        cur = conn.execute(
            """INSERT INTO products (name, category, unit_price, stock_qty, reorder_level, expiry_date,
                                     supplier_id, barcode) VALUES (?, ?, ?, 0, ?, NULL, ?, ?)""",
            (name, cat, float(price), reorder, sup, barcode),
        )
        products.append({"id": cur.lastrowid, "price": float(price), "weight": weight,
                         "shelf": shelf, "reorder": reorder})

    # Sales history
    cashiers = [user_ids["cashier1"], user_ids["cashier2"], user_ids["admin"]]
    weights = [p["weight"] for p in products]
    n_sales = n_items = 0
    start = today - timedelta(days=days - 1)
    for offset in range(days):
        day = start + timedelta(days=offset)
        trend = 1 + 0.35 * offset / days                     # business growing
        weekend = 1.45 if day.weekday() >= 5 else 1.0
        festive = 1.3 if day.month in (10, 11) else 1.0      # Dussehra / Diwali season
        bills_today = max(1, int(rng.gauss(6.5, 1.8) * trend * weekend * festive))
        times = sorted(random_time(rng) for _ in range(bills_today))
        for t in times:
            if day == today and t > datetime.now().time():
                continue
            k = rng.choices([1, 2, 3, 4, 5, 6, 8], weights=[10, 18, 22, 18, 14, 10, 8])[0]
            chosen = {}
            for p in rng.choices(products, weights=weights, k=k):
                chosen[p["id"]] = chosen.get(p["id"], 0) + rng.choices([1, 2, 3], weights=[70, 22, 8])[0]
            price_of = {p["id"]: p["price"] for p in products}
            subtotal = round(sum(price_of[pid] * q for pid, q in chosen.items()), 2)
            pct = rng.choices([0, 5, 10], weights=[82, 13, 5])[0] if subtotal >= 500 else 0
            discount = round(subtotal * pct / 100, 2)
            cur = conn.execute(
                """INSERT INTO sales (sale_date, sale_time, user_id, subtotal, discount, total_amount)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (day.isoformat(), t.strftime("%H:%M:%S"), rng.choices(cashiers, weights=[48, 42, 10])[0],
                 subtotal, discount, round(subtotal - discount, 2)),
            )
            sale_id = cur.lastrowid
            conn.executemany(
                "INSERT INTO sale_items (sale_id, product_id, quantity, price) VALUES (?, ?, ?, ?)",
                [(sale_id, pid, q, price_of[pid]) for pid, q in chosen.items()],
            )
            n_sales += 1
            n_items += len(chosen)

    # Current stock and expiry dates
    for idx, p in enumerate(products):
        if idx % 11 == 3:                # a few items at or below reorder level
            stock = rng.randint(0, p["reorder"])
        else:
            stock = rng.randint(p["reorder"] + 3, p["reorder"] * 3 + 12)
        if p["shelf"] is None:
            expiry = None
        elif idx % 7 == 0:               # some batches close to expiry
            expiry = (today + timedelta(days=rng.randint(1, 14))).isoformat()
        else:
            expiry = (today + timedelta(days=rng.randint(max(2, p["shelf"] // 3), p["shelf"] + 5))).isoformat()
        conn.execute("UPDATE products SET stock_qty = ?, expiry_date = ? WHERE product_id = ?",
                     (stock, expiry, p["id"]))

    conn.commit()
    conn.close()
    if verbose:
        print(f"Seeded {db_path}: {len(USERS)} users, {len(SUPPLIERS)} suppliers, "
              f"{len(products)} products, {n_sales} sales, {n_items} sale items "
              f"({start} to {today}).")
    return n_sales, n_items


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--db", default=os.environ.get("GREENLEAF_DB", os.path.join(here, "instance", "greenleaf.db")))
    ap.add_argument("--days", type=int, default=180)
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()
    seed(args.db, args.days, args.seed)
