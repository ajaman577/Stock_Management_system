import datetime

class AlertManager:
    def __init__(self, inventory_manager):
        self.im = inventory_manager
        # In a real scenario, you'd store this in the DB
        self.manager_phone = "+256700000000" 

    def check_and_notify(self, product_id):
        """
        Checks if a specific product has hit its low-stock limit.
        If it has, it triggers a 'Notification Event'.
        """
        # 1. Get the current status from the DB
        query = "SELECT item_name, quantity, low_stock_level FROM products WHERE id = ?"
        result = self.im.db.execute_query(query, (product_id,))
        
        if result:
            name, qty, threshold = result[0]
            if qty <= threshold:
                self._trigger_sms(name, qty)
                return True, f"Alert: {name} is low ({qty} left)!"
        
        return False, ""

    def _trigger_sms(self, item_name, current_qty):
        """
        [SIMULATED SMS GATEWAY]
        This is where you'd call an API like Africa's Talking.
        """
        timestamp = datetime.datetime.now().strftime("%H:%M")
        print(f"\n[SMS SENT TO {self.manager_phone}] @ {timestamp}")
        print(f"MESSAGE: Stock Alert! {item_name} has dropped to {current_qty}. Please restock.")
        print("-" * 40)