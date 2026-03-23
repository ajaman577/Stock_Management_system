import sqlite3
import os

class DatabaseManager:
    def __init__(self, db_name="database/stock.db"):
        self.db_path = db_name
        # Ensure the directory exists
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        self.initialize_db()

    def _get_connection(self):
        conn = sqlite3.connect(self.db_path)
        conn.execute("PRAGMA foreign_keys = ON;") 
        return conn

    def initialize_db(self):
        """Creates tables and seeds default data to prevent FK errors."""
        commands = [
            # 1. Users Table
            """CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                role TEXT NOT NULL
            )""",
            # 2. Categories Table
            """CREATE TABLE IF NOT EXISTS categories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL
            )""",
            # 3. Suppliers Table
            """CREATE TABLE IF NOT EXISTS suppliers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                contact TEXT
            )""",
            # 4. Products Table
            """CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                barcode TEXT UNIQUE,
                item_name TEXT NOT NULL,
                category_id INTEGER,
                supplier_id INTEGER,
                quantity INTEGER DEFAULT 0,
                price REAL DEFAULT 0.0,
                low_stock_level INTEGER DEFAULT 5,
                FOREIGN KEY (category_id) REFERENCES categories (id),
                FOREIGN KEY (supplier_id) REFERENCES suppliers (id)
            )""",
            # 5. Transactions Table
            """CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_id INTEGER,
                user_id INTEGER,
                type TEXT,
                qty INTEGER,
                total_val REAL,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (product_id) REFERENCES products (id),
                FOREIGN KEY (user_id) REFERENCES users (id)
            )"""
        ]

        try:
            with self._get_connection() as conn:
                for cmd in commands:
                    conn.execute(cmd)
                
                # SEEDING: Guarantees ID 1 exists for both to prevent FK Failure
                conn.execute("INSERT OR IGNORE INTO categories (id, name) VALUES (1, 'General')")
                conn.execute("INSERT OR IGNORE INTO suppliers (id, name, contact) VALUES (1, 'Default Supplier', 'N/A')")
                conn.commit()
            print("[DB] Database initialized and seeded successfully.")
        except Exception as e:
            print(f"Database Error: {e}")

    def execute_query(self, query, params=(), commit=False):
        """Standard wrapper for running SQL commands."""
        try:
            with self._get_connection() as conn:
                cursor = conn.execute(query, params)
                if commit:
                    conn.commit()
                    return True
                return cursor.fetchall()
        except Exception as e:
            print(f"Database Error: {e}")
            return None