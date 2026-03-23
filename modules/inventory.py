import sqlite3
from datetime import datetime

class InventoryManager:
    def __init__(self, db_manager):
        """
        The Central Engine for Stock Logic.
        Handles: CRUD, Barcode Scanning, Transaction History, and Low Stock Alerts.
        """
        self.db = db_manager

    # --- CATEGORY & SUPPLIER MANAGEMENT ---
    def add_category(self, name):
        """Adds a new trade category (e.g., 'Hardware', 'Stationery')."""
        query = "INSERT INTO categories (name) VALUES (?)"
        return self.db.execute_query(query, (name,), commit=True)

    def get_categories(self):
        """Returns all categories for UI dropdowns."""
        return self.db.execute_query("SELECT id, name FROM categories")

    def add_supplier(self, name, contact):
        """Links commodities to professional supply sources."""
        query = "INSERT INTO suppliers (name, contact) VALUES (?, ?)"
        return self.db.execute_query(query, (name, contact), commit=True)

    def get_suppliers(self):
        """Returns all suppliers for UI dropdowns."""
        return self.db.execute_query("SELECT id, name, contact FROM suppliers")

    # --- PRODUCT CRUD ---
    def add_product(self, barcode, name, cat_id, sup_id, qty, price, low_limit):
        """[CREATE] - Inserts a new commodity into the relational schema."""
        query = """
            INSERT INTO products (barcode, item_name, category_id, supplier_id, quantity, price, low_stock_level)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """
        return self.db.execute_query(query, (barcode, name, cat_id, sup_id, qty, price, low_limit), commit=True)

    def get_full_inventory(self):
        """[READ] - Professional view using JOINs for names instead of IDs."""
        query = """
            SELECT 
                p.id, p.barcode, p.item_name, c.name, s.name, p.quantity, p.price, p.low_stock_level
            FROM products p
            LEFT JOIN categories c ON p.category_id = c.id
            LEFT JOIN suppliers s ON p.supplier_id = s.id
        """
        return self.db.execute_query(query)

    def update_product_details(self, p_id, name, price, low_limit):
        """[UPDATE] - Modifies static product attributes."""
        query = "UPDATE products SET item_name = ?, price = ?, low_stock_level = ? WHERE id = ?"
        return self.db.execute_query(query, (name, price, low_limit, p_id), commit=True)

    def delete_product(self, p_id):
        """[DELETE] - Physical removal of a commodity from the registry."""
        return self.db.execute_query("DELETE FROM products WHERE id = ?", (p_id,), commit=True)

    # --- TRANSACTION LOGIC (STOCK MOVEMENT & ALERTS) ---
    def record_movement(self, product_id, user_id, move_type, qty, price_at_time):
        """
        [TRANSACTION LOGIC] - Records 'IN' (Restock) or 'OUT' (Sale/Scan).
        Atomic operation: Updates quantity AND logs to the ledger.
        Also triggers an SMS/Console Alert if stock hits the danger zone.
        """
        total_val = qty * price_at_time
        modifier = -1 if move_type == 'OUT' else 1
        
        update_query = "UPDATE products SET quantity = quantity + ? WHERE id = ?"
        ledger_query = """
            INSERT INTO transactions (product_id, user_id, type, qty, total_val)
            VALUES (?, ?, ?, ?, ?)
        """
        
        try:
            with self.db._get_connection() as conn:
                # 1. Update the actual stock count
                conn.execute(update_query, (qty * modifier, product_id))
                # 2. Log the trade for accountability
                conn.execute(ledger_query, (product_id, user_id, move_type, qty, total_val))
                conn.commit()
                
                # 3. TRIGGER: Check for Low Stock after every 'OUT' movement
                if move_type == 'OUT':
                    self._check_low_stock_trigger(product_id)
                
                return True
        except Exception as e:
            print(f"Movement Recording Error: {e}")
            return False

    def _check_low_stock_trigger(self, product_id):
        """Internal logic to simulate an SMS Alert when thresholds are breached."""
        query = "SELECT item_name, quantity, low_stock_level FROM products WHERE id = ?"
        res = self.db.execute_query(query, (product_id,))
        if res:
            name, current, limit = res[0]
            if current <= limit:
                # Professional notification simulation
                timestamp = datetime.now().strftime("%H:%M")
                print(f"\n--- [SMS ALERT SENT] ---")
                print(f"TIME: {timestamp}")
                print(f"TO: Manager (+256 Manager Phone)")
                print(f"MSG: Critical Alert! {name} is at {current} units. Please restock immediately.")
                print(f"------------------------\n")

    def get_recent_transactions(self, limit=15):
        """[RECENT TRANSACTIONS] - Fetches latest audit trail for the Dashboard."""
        query = """
            SELECT t.timestamp, p.item_name, t.type, t.qty, t.total_val, u.username
            FROM transactions t
            JOIN products p ON t.product_id = p.id
            JOIN users u ON t.user_id = u.id
            ORDER BY t.timestamp DESC LIMIT ?
        """
        return self.db.execute_query(query, (limit,))

    # --- ANALYTICS & SCANNING ---
    def find_by_barcode(self, barcode_string):
        """[BARCODE SCANNING] - Instant lookup for scanning UI."""
        query = "SELECT id, item_name, quantity, price FROM products WHERE barcode = ?"
        result = self.db.execute_query(query, (barcode_string,))
        return result[0] if result else None

    def get_low_stock_alerts(self):
        """[LOW STOCK LEVELS] - Identifies items hitting the danger zone for Dashboard cards."""
        query = "SELECT item_name, quantity, low_stock_level FROM products WHERE quantity <= low_stock_level"
        return self.db.execute_query(query)

    def get_inventory_valuation(self):
        """[TOTAL STOCK VALUES] - Calculates net worth of current warehouse stock."""
        query = "SELECT SUM(quantity * price) FROM products"
        result = self.db.execute_query(query)
        return result[0][0] if result and result[0][0] else 0.0