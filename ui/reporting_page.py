import customtkinter as ctk
from tkinter import ttk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

class DashboardPage(ctk.CTkFrame):
    def __init__(self, parent, inventory_manager, auth_manager):
        super().__init__(parent)
        self.im = inventory_manager
        self.auth = auth_manager

        # Layout Configuration
        self.grid_columnconfigure((0, 1, 2), weight=1)
        self.grid_rowconfigure(1, weight=1)

        # --- SECTION 1: 4IR ECONOMIC METRIC CARDS ---
        # Card 1: Total Valuation (Selling Price)
        self.val_card = self.create_metric_card("Inventory Value (UGX)", "0", 0, "#3498DB")
        # Card 2: Potential Profit (Margin Analysis)
        self.profit_card = self.create_metric_card("Potential Profit (UGX)", "0", 1, "#2ECC71")
        # Card 3: System Status / Active User
        self.status_card = self.create_metric_card("Security Status", "Secured", 2, "#F1C40F")

        # --- SECTION 2: VISUAL ANALYTICS (Matplotlib) ---
        self.chart_frame = ctk.CTkFrame(self)
        self.chart_frame.grid(row=1, column=0, columnspan=2, padx=20, pady=20, sticky="nsew")
        
        # --- SECTION 3: RECENT AUDIT TRAIL ---
        self.audit_frame = ctk.CTkFrame(self)
        self.audit_frame.grid(row=1, column=2, padx=20, pady=20, sticky="nsew")
        
        ctk.CTkLabel(self.audit_frame, text="Recent Trade Activity", font=("Arial", 16, "bold")).pack(pady=10)
        
        self.tree = ttk.Treeview(self.audit_frame, columns=("Item", "Type", "Qty"), show="headings", height=12)
        self.tree.heading("Item", text="ITEM")
        self.tree.heading("Type", text="TYPE")
        self.tree.heading("Qty", text="QTY")
        self.tree.column("Item", width=100)
        self.tree.column("Type", width=60)
        self.tree.column("Qty", width=50)
        self.tree.pack(fill="both", expand=True, padx=10, pady=10)

        self.refresh_dashboard()

    def create_metric_card(self, title, value, col, color):
        card = ctk.CTkFrame(self, height=120)
        card.grid(row=0, column=col, padx=20, pady=20, sticky="nsew")
        
        ctk.CTkLabel(card, text=title, font=("Arial", 13, "bold")).pack(pady=(15, 0))
        val_lbl = ctk.CTkLabel(card, text=value, font=("Arial", 20, "bold"), text_color=color)
        val_lbl.pack(pady=(5, 15))
        return val_lbl

    def refresh_dashboard(self):
        """Triggers the 4IR calculation engine to update the UI."""
        # 1. Update Valuation & Profitability
        total_val = self.im.get_inventory_valuation()
        self.val_card.configure(text=f"{total_val:,.0f}")
        
        est_profit = self.im.get_total_profit_estimate()
        self.profit_card.configure(text=f"{est_profit:,.0f}")
        
        # 2. Update Transaction Audit
        for i in self.tree.get_children(): self.tree.delete(i)
        recent = self.im.get_recent_transactions(limit=10)
        for r in recent:
            # Format: (timestamp, item_name, type, qty, total_val, username)
            self.tree.insert("", "end", values=(r[1], r[2], r[3]))

        # 3. Re-render Analytics Chart
        self.render_stock_chart()

    def render_stock_chart(self):
        """Visualizes Stock Levels vs. Safety Limits (Section 3.2)."""
        for widget in self.chart_frame.winfo_children(): widget.destroy()

        data = self.im.get_full_inventory()
        if not data:
            ctk.CTkLabel(self.chart_frame, text="Waiting for Trade Data...").pack(expand=True)
            return

        # Top 6 Items for clarity
        names = [d[2][:12] for d in data[:6]]
        qtys = [d[5] for d in data[:6]]
        limits = [d[8] for d in data[:6]]

        fig, ax = plt.subplots(figsize=(6, 4), dpi=100)
        fig.patch.set_facecolor('#2B2B2B')
        ax.set_facecolor('#2B2B2B')

        x = range(len(names))
        # Current Stock Bars
        ax.bar(x, qtys, width=0.4, label='Current Stock', color='#3498DB', alpha=0.8)
        # Safety Limit Line
        ax.step(x, limits, where='mid', label='Min Limit Trigger', color='#E74C3C', linestyle='--', linewidth=2)

        ax.set_xticks(x)
        ax.set_xticklabels(names, color='white', rotation=15, fontsize=9)
        ax.tick_params(axis='y', colors='white')
        ax.set_title("Stock Health Analysis", color='white', pad=20, fontsize=14)
        ax.legend(facecolor='#2B2B2B', labelcolor='white')
        
        # Remove spine borders for a clean 4IR look
        for spine in ax.spines.values(): spine.set_visible(False)

        canvas = FigureCanvasTkAgg(fig, master=self.chart_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)
        plt.close(fig)