import customtkinter as ctk
from tkinter import ttk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

class DashboardPage(ctk.CTkFrame):
    def __init__(self, parent, inventory_manager, auth_manager):
        """
        The Executive Overview.
        Displays Key Metrics and a visual Stock Level Chart.
        """
        super().__init__(parent)
        self.im = inventory_manager
        self.auth = auth_manager

        # Layout Configuration
        self.grid_columnconfigure((0, 1, 2), weight=1)
        self.grid_rowconfigure(1, weight=1)

        # --- SECTION 1: KEY METRIC CARDS ---
        self.total_value_card = self.create_metric_card("Total Inventory Value", "UGX 0", 0)
        self.low_stock_card = self.create_metric_card("Low Stock Alerts", "0 Items", 1)
        self.user_card = self.create_metric_card("Active Session", "...", 2)

        # --- SECTION 2: VISUAL ANALYTICS (CHART) ---
        self.chart_frame = ctk.CTkFrame(self)
        self.chart_frame.grid(row=1, column=0, columnspan=2, padx=20, pady=20, sticky="nsew")
        
        # --- SECTION 3: RECENT ACTIVITY LIST ---
        self.activity_frame = ctk.CTkFrame(self)
        self.activity_frame.grid(row=1, column=2, padx=20, pady=20, sticky="nsew")
        
        ctk.CTkLabel(self.activity_frame, text="Recent Transactions", font=("Arial", 16, "bold")).pack(pady=10)
        
        self.tree = ttk.Treeview(self.activity_frame, columns=("Item", "Type", "Qty"), show="headings", height=10)
        self.tree.heading("Item", text="ITEM")
        self.tree.heading("Type", text="TYPE")
        self.tree.heading("Qty", text="QTY")
        self.tree.column("Item", width=100)
        self.tree.column("Type", width=50)
        self.tree.column("Qty", width=50)
        self.tree.pack(fill="both", expand=True, padx=5, pady=5)

        self.refresh_dashboard()

    def create_metric_card(self, title, value, col):
        card = ctk.CTkFrame(self, height=100)
        card.grid(row=0, column=col, padx=20, pady=20, sticky="nsew")
        
        title_lbl = ctk.CTkLabel(card, text=title, font=("Arial", 12))
        title_lbl.pack(pady=(10, 0))
        
        val_lbl = ctk.CTkLabel(card, text=value, font=("Arial", 22, "bold"), text_color="#3498DB")
        val_lbl.pack(pady=(0, 10))
        return val_lbl

    def refresh_dashboard(self):
        """Updates all metrics, the transaction list, and the chart."""
        # 1. Update Metrics
        val = self.im.get_inventory_valuation()
        self.total_value_card.configure(text=f"UGX {val:,.0f}")
        
        low_items = self.im.get_low_stock_alerts()
        self.low_stock_card.configure(text=f"{len(low_items)} Items")
        self.low_stock_card.configure(text_color="#E74C3C" if len(low_items) > 0 else "#2ECC71")
        
        user = self.auth.current_user.get('username', 'N/A') if self.auth.current_user else "N/A"
        self.user_card.configure(text=user.upper())

        # 2. Update Transaction List
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Fetching last 10 movements (assuming get_recent_transactions exists in inventory.py)
        # result format: (timestamp, item_name, type, qty, total_val, username)
        recent = self.im.get_recent_transactions(limit=10)
        for r in recent:
            self.tree.insert("", "end", values=(r[1], r[2], r[3]))

        # 3. Update Chart
        self.update_chart()

    def update_chart(self):
        """Generates a Bar Chart showing current stock vs low stock limits."""
        # Clear previous chart if exists
        for widget in self.chart_frame.winfo_children():
            widget.destroy()

        inventory = self.im.get_full_inventory()
        if not inventory:
            ctk.CTkLabel(self.chart_frame, text="No Data to Display Chart").pack(expand=True)
            return

        # Extract data for top 5 items to keep chart clean
        names = [item[2][:10] for item in inventory[:5]] # Shorten names
        qtys = [item[5] for item in inventory[:5]]
        limits = [item[7] for item in inventory[:5]]

        # Create Matplotlib Figure
        fig, ax = plt.subplots(figsize=(5, 4), dpi=100)
        fig.patch.set_facecolor('#2B2B2B') # Match Dark Mode
        ax.set_facecolor('#2B2B2B')

        x = range(len(names))
        ax.bar(x, qtys, width=0.4, label='Current Stock', color='#3498DB', align='center')
        ax.step(x, limits, where='mid', label='Min Limit', color='#E74C3C', linestyle='--')

        ax.set_xticks(x)
        ax.set_xticklabels(names, color='white', rotation=15)
        ax.tick_params(axis='y', colors='white')
        ax.set_title("Top 5 Stock Levels", color='white', pad=20)
        ax.legend()

        # Embed in Tkinter
        canvas = FigureCanvasTkAgg(fig, master=self.chart_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)
        plt.close(fig) # Prevent memory leaks