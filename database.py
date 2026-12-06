import sqlite3
from datetime import datetime


# DATABASE CONNECTION
def get_connection():
    return sqlite3.connect("premanand.db")


# CREATE DATABASE TABLES
def create_tables():

    conn = get_connection()
    cursor = conn.cursor()

    # Products Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            price_per_kg REAL NOT NULL,
            stock_kg REAL DEFAULT 0
        )
    """)

    # Sales Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sales (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_name TEXT,
            total_amount REAL NOT NULL,
            sale_date TEXT NOT NULL
        )
    """)

    # Sale Items Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sale_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sale_id INTEGER NOT NULL,
            product_id INTEGER NOT NULL,
            product_name TEXT NOT NULL,
            price_per_kg REAL NOT NULL,
            quantity_kg REAL NOT NULL,
            amount REAL NOT NULL,
            FOREIGN KEY (sale_id) REFERENCES sales(id),
            FOREIGN KEY (product_id) REFERENCES products(id)
        )
    """)

    conn.commit()
    conn.close()


# DEFAULT PRODUCTS
def add_default_products():

    conn = get_connection()
    cursor = conn.cursor()

    products = [
        ("Pedha", 480),
        ("Chiwada", 320),
        ("Daliya", 320),
        ("Ganthiya", 320),
        ("Papdi", 320),
        ("Shev", 320),
        ("Farali Chiwada", 320)
    ]

    for name, price in products:

        cursor.execute("""
            INSERT OR IGNORE INTO products
            (name, price_per_kg)
            VALUES (?, ?)
        """, (name, price))

    conn.commit()
    conn.close()


# GET ALL PRODUCTS
def get_products():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, name, price_per_kg, stock_kg
        FROM products
        ORDER BY id
    """)

    products = cursor.fetchall()

    conn.close()

    return products


# SAVE BILL AND REDUCE STOCK
def create_sale(customer_name, items):

    conn = get_connection()
    cursor = conn.cursor()

    try:

        total_amount = 0

        # Validate stock and calculate total
        for product_id, quantity_kg in items:

            cursor.execute("""
                SELECT name, price_per_kg, stock_kg
                FROM products
                WHERE id = ?
            """, (product_id,))

            product = cursor.fetchone()

            if product is None:
                raise ValueError("Product not found.")

            name, price, stock = product

            if quantity_kg <= 0:
                raise ValueError("Invalid quantity.")

            if quantity_kg > stock:
                raise ValueError(
                    f"Not enough stock for {name}. Available: {stock} KG"
                )

            total_amount += price * quantity_kg

        # Save Sale
        cursor.execute("""
            INSERT INTO sales
            (customer_name, total_amount, sale_date)
            VALUES (?, ?, ?)
        """, (
            customer_name,
            total_amount,
            datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        ))

        sale_id = cursor.lastrowid

        # Save Sale Items and Reduce Stock
        for product_id, quantity_kg in items:

            cursor.execute("""
                SELECT name, price_per_kg
                FROM products
                WHERE id = ?
            """, (product_id,))

            name, price = cursor.fetchone()

            amount = price * quantity_kg

            cursor.execute("""
                INSERT INTO sale_items
                (sale_id, product_id, product_name,
                 price_per_kg, quantity_kg, amount)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                sale_id,
                product_id,
                name,
                price,
                quantity_kg,
                amount
            ))

            cursor.execute("""
                UPDATE products
                SET stock_kg = stock_kg - ?
                WHERE id = ?
            """, (quantity_kg, product_id))

        conn.commit()

        return True, sale_id, total_amount

    except Exception as error:

        conn.rollback()

        return False, str(error), 0

    finally:

        conn.close()