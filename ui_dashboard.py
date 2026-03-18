import customtkinter as ctk

class DashboardWindow(ctk.CTk):
    def __init__(self, user_data):
        super().__init__()
        
        self.user_data = user_data
        self.role = user_data.get('role', 'Cashier')
        self.username = user_data.get('username', 'User')
        
        self.title(f"MartPOS - {self.role} Dashboard")
        self.geometry("1100x700")
        self.minsize(900, 600)
        self.after(100, lambda: self.state('zoomed'))
        
        # Sidebar for navigation
        self.sidebar_frame = ctk.CTkFrame(self, width=240, corner_radius=0, fg_color=("gray85", "gray10"))
        self.sidebar_frame.pack(side="left", fill="y")
        self.sidebar_frame.pack_propagate(False)
        
        self.logo_label = ctk.CTkLabel(self.sidebar_frame, text="🚀 MartPOS", font=ctk.CTkFont(size=24, weight="bold"))
        self.logo_label.pack(pady=(30, 5))
        
        self.user_label = ctk.CTkLabel(self.sidebar_frame, text=f"👤 {self.username} \n⭐ {self.role}", text_color="gray", font=ctk.CTkFont(size=14))
        self.user_label.pack(pady=(5, 30))
        
        # Role-based buttons
        self.create_sidebar_buttons()

        # Main Content Area
        self.main_frame = ctk.CTkFrame(self, corner_radius=15)
        self.main_frame.pack(side="right", fill="both", expand=True, padx=20, pady=20)
        
        self.welcome_label = ctk.CTkLabel(self.main_frame, text=f"Welcome to the Dashboard, {self.username}!", font=ctk.CTkFont(size=32, weight="bold"))
        self.welcome_label.pack(pady=(100, 20))
        
        self.instruction_label = ctk.CTkLabel(self.main_frame, text="Select a module from the sidebar menu to begin.", text_color="gray", font=ctk.CTkFont(size=16))
        self.instruction_label.pack(pady=10)
        
        self.icon_label = ctk.CTkLabel(self.main_frame, text="🏬", font=ctk.CTkFont(size=150))
        self.icon_label.pack(pady=50)

    def create_sidebar_buttons(self):
        btn_font = ctk.CTkFont(size=15, weight="bold")
        
        # All roles can see Point of Sale & Customers
        self.pos_btn = ctk.CTkButton(self.sidebar_frame, text="🛒 Point of Sale", height=45, anchor="w", font=btn_font, command=self.open_pos)
        self.pos_btn.pack(pady=5, padx=15, fill="x")
        
        self.customers_btn = ctk.CTkButton(self.sidebar_frame, text="👥 Customers", height=45, anchor="w", font=btn_font, command=self.open_customers)
        self.customers_btn.pack(pady=5, padx=15, fill="x")
        
        # Admin and Manager can see Inventory
        if self.role in ['Admin', 'Manager']:
            self.inventory_btn = ctk.CTkButton(self.sidebar_frame, text="📦 Inventory", height=45, anchor="w", font=btn_font, command=self.open_inventory)
            self.inventory_btn.pack(pady=5, padx=15, fill="x")
            
            self.products_btn = ctk.CTkButton(self.sidebar_frame, text="🏷️ Products", height=45, anchor="w", font=btn_font, command=self.open_products)
            self.products_btn.pack(pady=5, padx=15, fill="x")
            
        # Only Admin can see Reports and Users
        if self.role == 'Admin':
            self.reports_btn = ctk.CTkButton(self.sidebar_frame, text="📊 Reports", height=45, anchor="w", font=btn_font, command=self.open_reports)
            self.reports_btn.pack(pady=5, padx=15, fill="x")
            
            self.users_btn = ctk.CTkButton(self.sidebar_frame, text="⚙️ System Users", height=45, anchor="w", font=btn_font, command=self.open_users)
            self.users_btn.pack(pady=5, padx=15, fill="x")

        # Logout (Always visible at the bottom)
        self.logout_btn = ctk.CTkButton(self.sidebar_frame, text="🚪 Logout", fg_color="#C62828", hover_color="#B71C1C", height=45, anchor="center", font=btn_font, command=self.logout)
        self.logout_btn.pack(side="bottom", pady=20, padx=15, fill="x")
        
    def open_pos(self):
        from ui_pos import POSWindow
        POSWindow(self, self.user_data)

    def open_inventory(self):
        from ui_inventory import InventoryWindow
        InventoryWindow(self)

    def open_products(self):
        from ui_products import ProductsWindow
        ProductsWindow(self)

    def open_reports(self):
        from ui_reports import ReportsWindow
        ReportsWindow(self)

    def open_users(self):
        from ui_users import UsersWindow
        UsersWindow(self)

    def open_customers(self):
        from ui_customers import CustomersWindow
        CustomersWindow(self)

    def logout(self):
        self.destroy()
        from ui_login import LoginWindow
        app = LoginWindow()
        app.mainloop()

if __name__ == "__main__":
    app = DashboardWindow({"username": "admin", "role": "Admin"})
    app.mainloop()
