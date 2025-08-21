import sqlite3

def setup_database():
    conn = sqlite3.connect("sales.db")
    cursor = conn.cursor()

    # Create tables
    cursor.execute("CREATE TABLE IF NOT EXISTS customers (id INTEGER PRIMARY KEY, name TEXT)")
    cursor.execute("CREATE TABLE IF NOT EXISTS orders (id INTEGER PRIMARY KEY, customer_id INTEGER, order_date TEXT, amount REAL)")

    # Insert sample customers
    customers = [("Alice",), ("John",), ("Mary",)]
    cursor.executemany("INSERT OR IGNORE INTO customers (name) VALUES (?)", customers)

    # Insert sample orders
    orders = [
        (1, "2025-08-01", 200),
        (2, "2025-08-05", 150),
        (1, "2025-08-07", 100),
        (3, "2025-08-12", 300)
    ]
    cursor.executemany("INSERT OR IGNORE INTO orders (customer_id, order_date, amount) VALUES (?, ?, ?)", orders)

    conn.commit()
    conn.close()

if __name__ == "__main__":
    setup_database()
    print("Database setup complete ")
