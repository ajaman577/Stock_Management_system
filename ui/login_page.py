import customtkinter as ctk
from tkinter import messagebox

class LoginPage(ctk.CTkFrame):
    def __init__(self, parent, auth_manager, on_login_success):
        super().__init__(parent)
        self.auth = auth_manager
        self.on_success = on_login_success 

        # Layout
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure((0, 1), weight=1)

        self.login_card = ctk.CTkFrame(self, width=400, height=450, corner_radius=20)
        self.login_card.grid(row=1, column=0, padx=20, pady=20)
        self.login_card.grid_propagate(False)

        # UI Elements
        self.title_label = ctk.CTkLabel(
            self.login_card, 
            text="STOCK MASTER v1.0", 
            font=ctk.CTkFont(size=24, weight="bold")
        )
        self.title_label.pack(pady=(40, 10))

        self.username_entry = ctk.CTkEntry(
            self.login_card, 
            placeholder_text="Username", 
            width=280, 
            height=45
        )
        self.username_entry.pack(pady=10)

        self.password_entry = ctk.CTkEntry(
            self.login_card, 
            placeholder_text="Password", 
            show="*", 
            width=280, 
            height=45
        )
        self.password_entry.pack(pady=10)

        self.login_button = ctk.CTkButton(
            self.login_card, 
            text="Login to System", 
            command=self.handle_login, 
            width=280, 
            height=45, 
            fg_color="#1F6AA5", 
            hover_color="#144870"
        )
        self.login_button.pack(pady=(30, 10))

        self.status_label = ctk.CTkLabel(self.login_card, text="", text_color="red")
        self.status_label.pack()

        # --- THE FIX: FOCUS & WINDOW BINDING ---
        # 1. Focus the name input immediately
        self.username_entry.focus_set()

        # 2. Bind to the Toplevel window instead of using 'bind_all'
        self.after(100, lambda: self.winfo_toplevel().bind("<Return>", self.handle_login))

    def handle_login(self, event=None):
        """Authenticates and triggers transition. Accepts 'event' from the bind."""
        user = self.username_entry.get()
        pw = self.password_entry.get()

        if self.auth.login(user, pw):
            # 3. Clean up the binding so Enter works normally in the Dashboard
            self.winfo_toplevel().unbind("<Return>")
            self.on_success()
        else:
            self.status_label.configure(text="Invalid Credentials", text_color="#E74C3C")
            self.password_entry.delete(0, 'end')
            self.password_entry.focus_set()