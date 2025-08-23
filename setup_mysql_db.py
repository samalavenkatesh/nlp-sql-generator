import pymysql

def setup_mysql():
    conn = pymysql.connect(
        host="localhost",
        user="root",         # ✅ Replace with your MySQL username
        password="venky413",     # ✅ Replace with your MySQL password
        database="sales_db",      # ✅ Make sure this database exists
        autocommit=True
    )
    cursor = conn.cursor()

    # Create tables
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS customers (
        id INT AUTO_INCREMENT PRIMARY KEY,
        name VARCHAR(100)
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS orders (
        id INT AUTO_INCREMENT PRIMARY KEY,
        customer_id INT,
        order_date DATE,
        amount DECIMAL(10, 2),
        FOREIGN KEY (customer_id) REFERENCES customers(id)
    )
    """)

    # Clean previous data (optional)
    cursor.execute("DELETE FROM orders")
    cursor.execute("DELETE FROM customers")

    # Insert sample customers
    customers = [("Alice",), ("Bob",), ("Charlie",)]
    cursor.executemany("INSERT INTO customers (name) VALUES (%s)", customers)

    # Insert sample orders
    orders = [
        (1, "2025-08-01", 200.00),
        (2, "2025-08-05", 150.00),
        (1, "2025-08-07", 100.00),
        (3, "2025-08-12", 300.00)
    ]
    cursor.executemany(
        "INSERT INTO orders (customer_id, order_date, amount) VALUES (%s, %s, %s)",
        orders
    )

    print("✅ MySQL database setup complete.")

    conn.close()

if __name__ == "__main__":
    setup_mysql()
