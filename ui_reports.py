import customtkinter as ctk
from tkinter import ttk
import database
from datetime import date

class ReportsWindow(ctk.CTkToplevel):
    def __init__(self, parent):
        super().__init__(parent)
        
        self.title("POS System - Reports & Analytics Dashboard")
        self.geometry("900x650")
        self.minsize(800, 600)
        self.after(100, lambda: self.state('zoomed'))
        
        self.transient(parent)
        self.grab_set()

        self.tab_view = ctk.CTkTabview(self)
        self.tab_view.pack(fill="both", expand=True, padx=20, pady=20)
        
        self.tab_sales = self.tab_view.add("Sales Overview")
        self.tab_cashiers = self.tab_view.add("Cashier Performance")
        self.tab_products = self.tab_view.add("Product Analytics")

        self.setup_sales_tab()
        self.setup_cashiers_tab()
        self.setup_products_tab()

    def setup_sales_tab(self):
        conn = database.get_connection()
        cursor = conn.cursor()
        
        # Total Sales All Time
        cursor.execute("SELECT SUM(total_amount), COUNT(sale_id) FROM Sales")
        all_time = cursor.fetchone()
        t_amt = all_time[0] if all_time[0] else 0
        t_count = all_time[1] if all_time[1] else 0
        
        # Today's Sales
        today_str = date.today().strftime("%Y-%m-%d")
        cursor.execute("SELECT SUM(total_amount), COUNT(sale_id) FROM Sales WHERE date LIKE ?", (f"{today_str}%",))
        today_stats = cursor.fetchone()
        td_amt = today_stats[0] if today_stats[0] else 0
        td_count = today_stats[1] if today_stats[1] else 0
        
        # Payment Methods
        cursor.execute("SELECT payment_method, SUM(amount) FROM Payments GROUP BY payment_method")
        payments = cursor.fetchall()
        
        conn.close()

        # UI
        cards_frame = ctk.CTkFrame(self.tab_sales, fg_color="transparent")
        cards_frame.pack(fill="x", pady=20)
        
        self._create_metric_card(cards_frame, "Today's Revenue", f"GH₵{td_amt:,.2f}").pack(side="left", fill="both", expand=True, padx=10)
        self._create_metric_card(cards_frame, "Today's Transactions", str(td_count)).pack(side="left", fill="both", expand=True, padx=10)
        self._create_metric_card(cards_frame, "All-Time Revenue", f"GH₵{t_amt:,.2f}").pack(side="left", fill="both", expand=True, padx=10)

        ctk.CTkLabel(self.tab_sales, text="Revenue by Payment Method", font=ctk.CTkFont(size=18, weight="bold")).pack(pady=20)
        
        columns = ("Payment Method", "Total Revenue")
        tree = ttk.Treeview(self.tab_sales, columns=columns, show="headings", height=8)
        for col in columns: tree.heading(col, text=col)
        tree.pack(fill="both", expand=True, padx=20, pady=10)
        
        for p in payments:
            tree.insert("", "end", values=(p['payment_method'], f"GH₵{p[1]:,.2f}" if p[1] else "GH₵0.00"))

    def setup_cashiers_tab(self):
        conn = database.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT u.username, COUNT(s.sale_id) as transactions, SUM(s.total_amount) as revenue
            FROM Users u
            LEFT JOIN Sales s ON u.user_id = s.user_id
            GROUP BY u.user_id
            ORDER BY revenue DESC
        ''')
        cashiers = cursor.fetchall()
        conn.close()
        
        ctk.CTkLabel(self.tab_cashiers, text="Cashier Performance", font=ctk.CTkFont(size=18, weight="bold")).pack(pady=10)
        
        columns = ("Cashier Username", "Transactions Processed", "Total Revenue Generated")
        tree = ttk.Treeview(self.tab_cashiers, columns=columns, show="headings")
        for col in columns: 
            tree.heading(col, text=col)
            tree.column(col, width=150)
        tree.pack(fill="both", expand=True, padx=20, pady=10)
        
        for c in cashiers:
            rev = c['revenue'] if c['revenue'] else 0
            tree.insert("", "end", values=(c['username'], c['transactions'], f"GH₵{rev:,.2f}"))

    def setup_products_tab(self):
        conn = database.get_connection()
        cursor = conn.cursor()
        
        # Best Selling Products
        cursor.execute('''
            SELECT p.product_name, SUM(si.quantity) as total_sold
            FROM Sales_Items si
            JOIN Products p ON si.product_id = p.product_id
            GROUP BY p.product_id
            ORDER BY total_sold DESC
            LIMIT 15
        ''')
        top_products = cursor.fetchall()
        conn.close()
        
        ctk.CTkLabel(self.tab_products, text="Top Selling Products (All Time)", font=ctk.CTkFont(size=18, weight="bold")).pack(pady=10)
        
        columns = ("Product Name", "Units Sold")
        tree = ttk.Treeview(self.tab_products, columns=columns, show="headings")
        for col in columns: 
            tree.heading(col, text=col)
        tree.pack(fill="both", expand=True, padx=20, pady=10)
        
        for p in top_products:
            tree.insert("", "end", values=(p['product_name'], p['total_sold']))

    def _create_metric_card(self, parent, title, value):
        frame = ctk.CTkFrame(parent, corner_radius=10, border_width=2, border_color="gray")
        ctk.CTkLabel(frame, text=title, text_color="gray", font=ctk.CTkFont(size=14)).pack(pady=(15, 0))
        ctk.CTkLabel(frame, text=value, font=ctk.CTkFont(size=28, weight="bold")).pack(pady=(5, 15))
        return frame
