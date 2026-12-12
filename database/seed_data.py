import sqlite3
from pathlib import Path
from datetime import date, timedelta

db_path = Path(__file__).resolve().parent / "retail.db"
conn = sqlite3.connect(db_path)
cursor = conn.cursor()
cursor.execute("PRAGMA foreign_keys = ON")

today = date.today()

customers = [
    ("CUS101", "Arjun Kumar", "arjun@example.com", "Premium"),
    ("CUS102", "Priya Sharma", "priya@example.com", "Regular"),
    ("CUS103", "Rahul Reddy", "rahul@example.com", "Regular"),
    ("CUS104", "Sneha Patel", "sneha@example.com", "Premium"),
    ("CUS105", "Karan Singh", "karan@example.com", "Regular"),
    ("CUS106", "Ananya Rao", "ananya@example.com", "Premium"),
    ("CUS107", "Rohan Gupta", "rohan@example.com", "Regular"),
    ("CUS108", "Meera Nair", "meera@example.com", "Regular"),
    ("CUS109", "Aditya Verma", "aditya@example.com", "Premium"),
    ("CUS110", "Divya Shah", "divya@example.com", "Regular")
]

cursor.executemany("""
    INSERT OR IGNORE INTO customers
    (customer_id, name, email, membership_type)
    VALUES (?, ?, ?, ?)
""", customers)


products = [
    ("PRD101", "Sony Wireless Headphones", "Electronics", 3999, 24, 12),
    ("PRD102", "Samsung Galaxy Smartphone", "Electronics", 24999, 15, 12),
    ("PRD103", "HP Laptop", "Electronics", 54999, 0, 12),
    ("PRD104", "Logitech Wireless Mouse", "Electronics", 1299, 45, 12),
    ("PRD105", "Samsung Smart TV", "Electronics", 32999, 8, 24),
    ("PRD106", "JBL Bluetooth Speaker", "Electronics", 2999, 12, 12),

    ("PRD107", "Philips Mixer Grinder", "Home Appliances", 3499, 18, 24),
    ("PRD108", "Prestige Induction Cooktop", "Home Appliances", 2499, 10, 12),
    ("PRD109", "LG Washing Machine", "Home Appliances", 27999, 5, 24),
    ("PRD110", "Philips Electric Kettle", "Home Appliances", 1499, 30, 12),

    ("PRD111", "Cotton T-Shirt", "Clothing", 599, 50, 0),
    ("PRD112", "Denim Jeans", "Clothing", 1499, 25, 0),
    ("PRD113", "Casual Shirt", "Clothing", 999, 0, 0),
    ("PRD114", "Running Shoes", "Clothing", 2499, 20, 0),

    ("PRD115", "Basmati Rice 5kg", "Groceries", 649, 100, 0),
    ("PRD116", "Cooking Oil 1L", "Groceries", 149, 80, 0),
    ("PRD117", "Organic Oats 1kg", "Groceries", 299, 60, 0),

    ("PRD118", "Dove Shampoo", "Personal Care", 349, 40, 0),
    ("PRD119", "Electric Toothbrush", "Personal Care", 1999, 15, 12),
    ("PRD120", "Nivea Moisturizer", "Personal Care", 449, 35, 0)
]

cursor.executemany("""
    INSERT OR IGNORE INTO products
    (product_id, product_name, category, price,
     stock_quantity, warranty_months)
    VALUES (?, ?, ?, ?, ?, ?)
""", products)


orders = [
    ("ORD1001", "CUS101", today - timedelta(days=8), "Delivered", 5298),
    ("ORD1002", "CUS102", today - timedelta(days=5), "Delivered", 54999),
    ("ORD1003", "CUS103", today - timedelta(days=60), "Delivered", 32999),
    ("ORD1004", "CUS104", today - timedelta(days=3), "Shipped", 24999),
    ("ORD1005", "CUS105", today - timedelta(days=10), "Delivered", 947),

    ("ORD1006", "CUS106", today - timedelta(days=12), "Delivered", 3499),
    ("ORD1007", "CUS107", today - timedelta(days=25), "Delivered", 2999),
    ("ORD1008", "CUS108", today - timedelta(days=2), "Processing", 2499),
    ("ORD1009", "CUS109", today - timedelta(days=4), "Delivered", 1998),
    ("ORD1010", "CUS110", today - timedelta(days=7), "Delivered", 1999),

    ("ORD1011", "CUS101", today - timedelta(days=15), "Delivered", 27999),
    ("ORD1012", "CUS102", today - timedelta(days=6), "Delivered", 1499),
    ("ORD1013", "CUS103", today - timedelta(days=40), "Delivered", 2499),
    ("ORD1014", "CUS104", today - timedelta(days=1), "Processing", 3999),
    ("ORD1015", "CUS105", today - timedelta(days=9), "Delivered", 798),

    ("ORD1016", "CUS106", today - timedelta(days=20), "Delivered", 1299),
    ("ORD1017", "CUS107", today - timedelta(days=400), "Delivered", 54999),
    ("ORD1018", "CUS108", today - timedelta(days=3), "Cancelled", 999),
    ("ORD1019", "CUS109", today - timedelta(days=11), "Delivered", 2999),
    ("ORD1020", "CUS110", today - timedelta(days=5), "Delivered", 1047),

    ("ORD1021", "CUS101", today - timedelta(days=30), "Delivered", 1499),
    ("ORD1022", "CUS102", today - timedelta(days=2), "Shipped", 32999),
    ("ORD1023", "CUS103", today - timedelta(days=6), "Delivered", 1198),
    ("ORD1024", "CUS104", today - timedelta(days=18), "Delivered", 2499),
    ("ORD1025", "CUS105", today - timedelta(days=4), "Delivered", 3499)
]

cursor.executemany("""
    INSERT OR IGNORE INTO orders
    (order_id, customer_id, order_date, status, total_amount)
    VALUES (?, ?, ?, ?, ?)
""", [
    (order_id, customer_id, order_date.isoformat(), status, total)
    for order_id, customer_id, order_date, status, total in orders
])


order_items = [
    ("ORD1001", "PRD101", 1, 3999),
    ("ORD1001", "PRD104", 1, 1299),

    ("ORD1002", "PRD103", 1, 54999),
    ("ORD1003", "PRD105", 1, 32999),
    ("ORD1004", "PRD102", 1, 24999),

    ("ORD1005", "PRD115", 1, 649),
    ("ORD1005", "PRD116", 2, 149),

    ("ORD1006", "PRD107", 1, 3499),
    ("ORD1007", "PRD106", 1, 2999),
    ("ORD1008", "PRD114", 1, 2499),

    ("ORD1009", "PRD112", 1, 1499),
    ("ORD1009", "PRD113", 1, 499),

    ("ORD1010", "PRD119", 1, 1999),
    ("ORD1011", "PRD109", 1, 27999),
    ("ORD1012", "PRD110", 1, 1499),
    ("ORD1013", "PRD108", 1, 2499),
    ("ORD1014", "PRD101", 1, 3999),

    ("ORD1015", "PRD118", 1, 349),
    ("ORD1015", "PRD120", 1, 449),

    ("ORD1016", "PRD104", 1, 1299),
    ("ORD1017", "PRD103", 1, 54999),
    ("ORD1018", "PRD113", 1, 999),
    ("ORD1019", "PRD106", 1, 2999),

    ("ORD1020", "PRD118", 3, 349),

    ("ORD1021", "PRD112", 1, 1499),
    ("ORD1022", "PRD105", 1, 32999),
    ("ORD1023", "PRD111", 2, 599),
    ("ORD1024", "PRD114", 1, 2499),
    ("ORD1025", "PRD107", 1, 3499)
]

cursor.executemany("""
    INSERT OR IGNORE INTO order_items
    (order_id, product_id, quantity, purchase_price)
    VALUES (?, ?, ?, ?)
""", order_items)


returns = [
    ("RET101", "ORD1006", "PRD107",
     (today - timedelta(days=2)).isoformat(),
     1, "Defective product", "Pending"),

    ("RET102", "ORD1012", "PRD110",
     (today - timedelta(days=3)).isoformat(),
     1, "Product not working", "Approved"),

    ("RET103", "ORD1013", "PRD108",
     (today - timedelta(days=10)).isoformat(),
     1, "Changed mind", "Rejected"),

    ("RET104", "ORD1020", "PRD118",
     (today - timedelta(days=2)).isoformat(),
     1, "Damaged packaging", "Completed"),

    ("RET105", "ORD1024", "PRD114",
     (today - timedelta(days=9)).isoformat(),
     1, "Incorrect size", "Completed")
]

cursor.executemany("""
    INSERT OR IGNORE INTO returns
    (return_id, order_id, product_id, return_date,
     quantity, reason, status)
    VALUES (?, ?, ?, ?, ?, ?, ?)
""", returns)

conn.commit()

tables = [
    "customers",
    "products",
    "orders",
    "order_items",
    "returns"
]

for table in tables:
    cursor.execute(f"SELECT COUNT(*) FROM {table}")
    print(f"Total {table}: {cursor.fetchone()[0]}")

conn.close()