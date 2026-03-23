import pandas as pd
import os
from datetime import datetime

class ReportManager:
    def __init__(self, inventory_manager):
        """
        Handles Professional Excel Export Logic.
        Requires: pip install pandas openpyxl
        """
        self.im = inventory_manager
        self.export_dir = "exports"
        # Ensure the 'exports' folder exists in your project root
        if not os.path.exists(self.export_dir):
            os.makedirs(self.export_dir)

    def _generate_path(self, report_name):
        """Creates a timestamped filename for the Excel file."""
        timestamp = datetime.now().strftime("%d_%b_%Y_%H%M")
        filename = f"{report_name}_{timestamp}.xlsx"
        return os.path.join(self.export_dir, filename)

    def _save_to_excel_perfectly(self, df, filename, sheet_name="Report"):
        """Saves the DataFrame and auto-adjusts column widths for a clean look."""
        try:
            with pd.ExcelWriter(filename, engine='openpyxl') as writer:
                df.to_excel(writer, index=False, sheet_name=sheet_name)
                
                # Auto-adjust columns width logic
                worksheet = writer.sheets[sheet_name]
                for col in worksheet.columns:
                    max_length = 0
                    column = col[0].column_letter # Get the column name
                    for cell in col:
                        try:
                            if len(str(cell.value)) > max_length:
                                max_length = len(str(cell.value))
                        except:
                            pass
                    adjusted_width = (max_length + 2)
                    worksheet.column_dimensions[column].width = adjusted_width
            return True
        except Exception as e:
            print(f"Excel Export Error: {e}")
            return False

    def export_full_inventory(self):
        """[TOTAL STOCK VALUES] - Exports the complete inventory with valuation."""
        data = self.im.get_full_inventory()
        columns = ["ID", "Barcode", "Item Name", "Category", "Supplier", "Qty", "Price", "Low Limit"]
        df = pd.DataFrame(data, columns=columns)
        
        # Add the 'Total Stock Value' calculation per item
        df["Total Valuation (UGX)"] = df["Qty"] * df["Price"]
        
        path = self._generate_path("Full_Inventory_Report")
        if self._save_to_excel_perfectly(df, path, "Stock Summary"):
            return path
        return None

    def export_low_stock_alerts(self):
        """[LOW STOCK LEVELS] - Exports items hitting the threshold."""
        data = self.im.get_low_stock_alerts()
        columns = ["Item Name", "Current Qty", "Threshold"]
        df = pd.DataFrame(data, columns=columns)
        
        path = self._generate_path("Low_Stock_Alerts")
        if self._save_to_excel_perfectly(df, path, "Restock List"):
            return path
        return None

    def export_transaction_history(self):
        """[RECENT TRANSACTIONS] - Exports the audit trail for accountability."""
        data = self.im.get_recent_transactions(limit=500) # Export a large history
        columns = ["Timestamp", "Item Name", "Type", "Qty Moved", "Total Value", "Staff Member"]
        df = pd.DataFrame(data, columns=columns)
        
        path = self._generate_path("Transaction_History")
        if self._save_to_excel_perfectly(df, path, "Audit Trail"):
            return path
        return None