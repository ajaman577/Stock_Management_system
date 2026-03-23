import customtkinter as ctk
from database.db_manager import DatabaseManager
from modules.auth import AuthManager
from modules.inventory import InventoryManager
from ui.login_page import LoginPage
from ui.dashboard_page import DashboardPage
from ui.inventory_page import InventoryPage

class StockMasterApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("INVENTORY SYSTEM V1.0")
        self.geometry("1100x700")
        ctk.set_appearance_mode("dark")

        # Initialize core logic
        self.db = DatabaseManager()
        self.auth = AuthManager(self.db)
        self.inventory = InventoryManager(self.db)

        # Main container for all pages
        self.container = ctk.CTkFrame(self)
        self.container.pack(fill="both", expand=True)
        self.container.grid_rowconfigure(0, weight=1)
        self.container.grid_columnconfigure(0, weight=1)

        self.pages = {}
        self.show_login()

    def show_login(self):
        """Clears the screen and displays the login page."""
        self.clear_container()
        login_frame = LoginPage(
            self.container, 
            self.auth, 
            on_login_success=self.show_main_interface
        )
        login_frame.grid(row=0, column=0, sticky="nsew")

    def show_main_interface(self):
        """Builds the layout with Sidebar and Content Area."""
        self.clear_container()
        
        # Sidebar Navigation
        self.nav_frame = ctk.CTkFrame(self.container, width=200, corner_radius=0)
        self.nav_frame.grid(row=0, column=0, sticky="nsew")
        
        ctk.CTkLabel(
            self.nav_frame, 
            text="STOCK MASTER", 
            font=ctk.CTkFont(size=20, weight="bold")
        ).pack(pady=20, padx=10)

        ctk.CTkButton(
            self.nav_frame, 
            text="Dashboard", 
            command=lambda: self.raise_page("dashboard")
        ).pack(pady=10, padx=10)

        ctk.CTkButton(
            self.nav_frame, 
            text="Inventory", 
            command=lambda: self.raise_page("inventory")
        ).pack(pady=10, padx=10)

        ctk.CTkButton(
            self.nav_frame, 
            text="Logout", 
            fg_color="transparent", 
            border_width=2, 
            text_color="white",
            command=self.show_login
        ).pack(side="bottom", pady=20, padx=10)

        # Content Area (Right Side)
        self.content_area = ctk.CTkFrame(self.container)
        self.content_area.grid(row=0, column=1, sticky="nsew", padx=10, pady=10)
        self.container.grid_columnconfigure(1, weight=5)

        # Initialize the actual pages
        self.pages["dashboard"] = DashboardPage(self.content_area, self.inventory, self.auth)
        self.pages["inventory"] = InventoryPage(self.content_area, self.inventory, self.auth)

        for page in self.pages.values():
            page.grid(row=0, column=0, sticky="nsew")

        self.raise_page("dashboard")

    def raise_page(self, page_name):
        """Switches visibility to the selected page and refreshes data."""
        page = self.pages.get(page_name)
        if page:
            # Refresh data whenever switching pages
            if hasattr(page, "refresh_dashboard"): page.refresh_dashboard()
            if hasattr(page, "refresh_table"): page.refresh_table()
            page.tkraise()

    def clear_container(self):
        """Utility to wipe the UI container before switching views."""
        for widget in self.container.winfo_children():
            widget.destroy()

if __name__ == "__main__":
    app = StockMasterApp()
    app.after(0, lambda: app.state("zoomed"))  # Start maximized
    app.mainloop()