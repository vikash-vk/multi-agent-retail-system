import sqlite3
from pathlib import Path

db_path = Path(__file__).resolve().parent / "retail.db"

def get_connection():
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row       # list of SQLite Row objects rather than ordinary tuples.
    return conn

def execute_query(query, params=()):
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(query, params)     # parameter binding

        rows = cursor.fetchall()

        return [dict(row) for row in rows]   # converting the result into dict
    finally:
        conn.close()

# fun1
def get_customer_details(customer_id):
    query = """
        SELECT * FROM customers
        WHERE customer_id = ?
    """
    return execute_query(query, (customer_id,))

# fun-2
def get_customer_orders(customer_id):
    query = """
        SELECT * FROM orders
        WHERE customer_id = ?
        ORDER BY order_date DESC
    """
    return execute_query(query, (customer_id,))

# fun-3
def get_order_details(order_id):
    query = """
        SELECT
            o.order_id,
            o.customer_id,
            o.order_date,
            o.status,
            o.total_amount,
            c.name AS customer_name,
            c.membership_type,
            p.product_id,
            p.product_name,
            p.category,
            oi.quantity,
            oi.purchase_price,
            p.warranty_months
        FROM orders o
        JOIN customers c
            ON o.customer_id = c.customer_id
        JOIN order_items oi
            ON o.order_id = oi.order_id
        JOIN products p
            ON oi.product_id = p.product_id
        WHERE o.order_id = ?
    """
    return execute_query(query, (order_id,))

# fun-4
def get_product_details(product_id):
    query = """
        SELECT * FROM products
        WHERE product_id = ?
    """
    return execute_query(query, (product_id,))

# fun-5
def search_products(keyword):
    query = """
        SELECT * FROM products
        WHERE product_name LIKE ?
        OR category LIKE ?
    """
    keyword = f"%{keyword}%"
    return execute_query(query, (keyword, keyword))

# fun-6
def get_return_status(order_id):
    query = """
        SELECT
            r.return_id,
            r.order_id,
            r.product_id,
            p.product_name,
            r.return_date,
            r.quantity,
            r.reason,
            r.status
        FROM returns r
        JOIN products p
            ON r.product_id = p.product_id
        WHERE r.order_id = ?
    """
    return execute_query(query, (order_id,))



# if __name__ == "__main__":

#     print("Customer Details:")
#     print(get_customer_details("CUS101"))

#     print("\nCustomer Orders:")
#     print(get_customer_orders("CUS101"))

#     print("\nOrder Details:")
#     print(get_order_details("ORD1001"))

#     print("\nProduct Details:")
#     print(get_product_details("PRD103"))

#     print("\nProduct Search:")
#     print(search_products("Samsung"))

#     print("\nReturn Status:")
#     print(get_return_status("ORD1006"))