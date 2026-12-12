import sqlite3

def connect_db():
    connection = sqlite3.connect("invetory.db")
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def create_tables():
    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS categories (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE NOT NULL
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS suppliers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    phone TEXT,
    email TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS products (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    category_id INTEGER,
    supplier_id INTEGER,
   quantity INTEGER DEFAULT 0,
    price REAL NOT NULL,
     recorder_level INTEGER DEFAULT 5,
      FOREIGN KEY (category_id) REFERENCES categories(id),
       FOREIGN KEY (supplier_id) REFERENCES suppliers(id)
    )
""")

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS stock_transactions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id INTEGER NOT NULL,
    transaction_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (product-id) REFERENCES products(id)
    )
    """)

    connection.commit()
    connection.close()


    if __name__ == "_main_":
        create_tables()
        print("Database and tables created successfully!")