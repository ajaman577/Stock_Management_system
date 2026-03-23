import customtkinter as ctk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime
import pandas as pd

class InventoryPage(ctk.CTkFrame):
    def __init__(self, parent, inventory_manager, auth_manager):
        """
        Universal Inventory Interface with Excel Export.
        """
        super().__init__(parent)
        self.im = inventory_manager
        self.auth = auth_manager
        self.selected_id = None

        # Grid Configuration
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        # --- SECTION 1: SEARCH & QUICK LOOKUP ---
        self.search_frame = ctk.CTkFrame(self)
        self.search_frame.grid(row=0, column=0, padx=20, pady=10, sticky="nsew")

        self.barcode_entry = ctk.CTkEntry(
            self.search_frame, 
            placeholder_text="Barcode (Optional for manual entry)", 
            width=300,
            height=40
        )
        self.barcode_entry.grid(row=0, column=0, padx=10, pady=10)
        self.barcode_entry.bind("<Return>", self.handle_scan)

        self.export_btn = ctk.CTkButton(
            self.search_frame, 
            text="Export to Excel", 
            fg_color="#1D6F42", # Excel Green
            hover_color="#145231",
            command=self.export_to_excel,
            width=120,
            height=40
        )
        self.export_btn.grid(row=0, column=1, padx=10)

        # --- SECTION 2: UNIVERSAL ACTION FORM ---
        self.form_frame = ctk.CTkFrame(self)
        self.form_frame.grid(row=1, column=0, padx=20, pady=10, sticky="nsew")

        self.name_in = ctk.CTkEntry(self.form_frame, placeholder_text="Item Name *", width=250)
        self.name_in.grid(row=0, column=0, padx=10, pady=10)

        self.qty_in = ctk.CTkEntry(self.form_frame, placeholder_text="Qty", width=100)
        self.qty_in.grid(row=0, column=1, padx=10, pady=10)

        self.price_in = ctk.CTkEntry(self.form_frame, placeholder_text="Price (UGX)", width=150)
        self.price_in.grid(row=0, column=2, padx=10, pady=10)

        self.limit_in = ctk.CTkEntry(self.form_frame, placeholder_text="Min Limit", width=100)
        self.limit_in.grid(row=0, column=3, padx=10, pady=10)

        self.btn_frame = ctk.CTkFrame(self.form_frame, fg_color="transparent")
        self.btn_frame.grid(row=1, column=0, columnspan=4, pady=10)

        self.add_btn = ctk.CTkButton(self.btn_frame, text="Register New", fg_color="#27AE60", command=self.add_item)
        self.add_btn.pack(side="left", padx=5)

        self.stock_in_btn = ctk.CTkButton(self.btn_frame, text="Stock IN (+)", fg_color="#2980B9", command=lambda: self.move_stock("IN"))
        self.stock_in_btn.pack(side="left", padx=5)

        self.stock_out_btn = ctk.CTkButton(self.btn_frame, text="Stock OUT (-)", fg_color="#C0392B", command=lambda: self.move_stock("OUT"))
        self.stock_out_btn.pack(side="left", padx=5)

        self.clear_btn = ctk.CTkButton(self.btn_frame, text="Clear", fg_color="gray", command=self.clear_form)
        self.clear_btn.pack(side="left", padx=5)

        # --- SECTION 3: DATA TABLE ---
        self.tree_frame = ctk.CTkFrame(self)
        self.tree_frame.grid(row=2, column=0, padx=20, pady=10, sticky="nsew")

        self.cols = ("ID", "Barcode", "ItemName", "Category", "Supplier", "Qty", "Price", "Limit")
        self.tree = ttk.Treeview(self.tree_frame, columns=self.cols, show="headings")
        
        for col in self.cols:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=120, anchor="center")

        self.tree.pack(fill="both", expand=True, padx=10, pady=10)
        self.tree.bind("<<TreeviewSelect>>", self.on_select)

        self.refresh_table()

    def export_to_excel(self):
        """Fetches all inventory data and saves it to a user-defined Excel file."""
        data = self.im.get_full_inventory()
        if not data:
            messagebox.showwarning("Export Failed", "There is no data to export.")
            return

        # Define file path
        file_path = filedialog.asksaveasfilename(
            defaultextension=".xlsx",
            filetypes=[("Excel files", "*.xlsx")],
            initialfile=f"Inventory_Report_{datetime.now().strftime('%Y-%m-%d')}.xlsx"
        )

        if file_path:
            try:
                # Convert list of tuples to DataFrame
                df = pd.DataFrame(data, columns=self.cols)
                # Export using openpyxl engine
                df.to_excel(file_path, index=False, engine='openpyxl')
                messagebox.showinfo("Export Success", f"Inventory exported successfully to:\n{file_path}")
            except Exception as e:
                messagebox.showerror("Export Error", f"An error occurred while saving:\n{e}")

    def handle_scan(self, event=None):
        code = self.barcode_entry.get().strip()
        if not code: return
        product = self.im.find_by_barcode(code)
        if product:
            self._fill_form(product)
            self.qty_in.focus_set()
        else:
            messagebox.showinfo("Not Found", "Item not found.")

    def _fill_form(self, p):
        self.selected_id = p[0]
        self.barcode_entry.delete(0, 'end')
        self.barcode_entry.insert(0, p[1] if "MAN-" not in p[1] else "")
        self.name_in.delete(0, 'end')
        self.name_in.insert(0, p[2])
        self.price_in.delete(0, 'end')
        self.price_in.insert(0, p[4])

    def add_item(self):
        try:
            name = self.name_in.get().strip()
            barcode = self.barcode_entry.get().strip() or f"MAN-{datetime.now().strftime('%S%f')}"
            qty = int(self.qty_in.get() or 0)
            price = float(self.price_in.get() or 0)
            limit = int(self.limit_in.get() or 5)
            if not name:
                messagebox.showwarning("Error", "Item Name is required.")
                return
            if self.im.add_product(barcode, name, 1, 1, qty, price, limit):
                self.refresh_table()
                self.clear_form()
        except ValueError:
            messagebox.showerror("Error", "Qty and Price must be numeric.")

    def move_stock(self, direction):
        if not self.selected_id:
            messagebox.showwarning("Error", "Select an item first.")
            return
        try:
            qty = int(self.qty_in.get())
            price = float(self.price_in.get())
            u_id = self.auth.current_user['id']
            if self.im.record_movement(self.selected_id, u_id, direction, qty, price):
                self.refresh_table()
                self.clear_form()
        except ValueError:
            messagebox.showerror("Error", "Check your inputs.")

    def on_select(self, event):
        selected = self.tree.focus()
        if selected:
            val = self.tree.item(selected, 'values')
            self.selected_id = val[0]
            self.barcode_entry.delete(0, 'end')
            self.barcode_entry.insert(0, val[1] if "MAN-" not in val[1] else "")
            self.name_in.delete(0, 'end')
            self.name_in.insert(0, val[2])
            self.price_in.delete(0, 'end')
            self.price_in.insert(0, val[6])
            self.qty_in.focus_set()

    def refresh_table(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        for row in self.im.get_full_inventory():
            self.tree.insert("", "end", values=row)

    def clear_form(self):
        self.selected_id = None
        for entry in [self.barcode_entry, self.name_in, self.qty_in, self.price_in, self.limit_in]:
            entry.delete(0, 'end')
        self.barcode_entry.focus_set()