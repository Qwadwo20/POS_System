import customtkinter as ctk
import database

class ReceiptWindow(ctk.CTkToplevel):
    def __init__(self, parent, sale_id):
        super().__init__(parent)
        
        self.title(f"Receipt - Transaction #{sale_id}")
        self.geometry("450x650")
        self.resizable(False, True)
        
        self.transient(parent)
        self.grab_set()

        self.sale_id = sale_id
        
        self.scroll_frame = ctk.CTkScrollableFrame(self, fg_color="white", corner_radius=5)
        self.scroll_frame.pack(fill="both", expand=True, padx=20, pady=(20, 10))
        
        self.close_btn = ctk.CTkButton(self, text="Close / Print", font=ctk.CTkFont(weight="bold"), command=self.destroy)
        self.close_btn.pack(pady=10, padx=20, fill="x")
        
        self.generate_receipt()

    def generate_receipt(self):
        conn = database.get_connection()
        cursor = conn.cursor()
        
        # 1. Get Sale info
        cursor.execute("SELECT * FROM Sales WHERE sale_id=?", (self.sale_id,))
        sale = cursor.fetchone()
        
        if not sale:
            ctk.CTkLabel(self.scroll_frame, text="Error: Sale not found.", text_color="red").pack(pady=20)
            conn.close()
            return
            
        # 2. Get Items
        cursor.execute('''
            SELECT p.product_name, si.quantity, si.price 
            FROM Sales_Items si
            JOIN Products p ON si.product_id = p.product_id
            WHERE si.sale_id = ?
        ''', (self.sale_id,))
        items = cursor.fetchall()
        
        # 3. Get Customer info if available
        customer_name = "Walk-in Customer"
        if sale['customer_id']:
            cursor.execute("SELECT name FROM Customers WHERE customer_id=?", (sale['customer_id'],))
            cust = cursor.fetchone()
            if cust:
                customer_name = cust['name']
                
        # 4. Cashier User info
        cashier_name = f"User #{sale['user_id']}"
        if sale['user_id']:
            cursor.execute("SELECT username FROM Users WHERE user_id=?", (sale['user_id'],))
            user = cursor.fetchone()
            if user: cashier_name = user['username']
                
        conn.close()
        
        # Generate UI lines
        font_main = ctk.CTkFont(family="Courier", size=14)
        font_bold = ctk.CTkFont(family="Courier", size=14, weight="bold")
        font_title = ctk.CTkFont(family="Courier", size=22, weight="bold")
        
        text_color = "black"

        def add_line(text, font=font_main, anchor="center"):
            ctk.CTkLabel(self.scroll_frame, text=text, font=font, text_color=text_color).pack(anchor=anchor)

        add_line("================================", font_bold)
        add_line("MartPOS", font_title)
        add_line("123 Market Street, Cityville")
        add_line("Tel: (555) 123-4567")
        add_line("================================", font_bold)
        
        add_line(f"Receipt No: #{self.sale_id}", anchor="w")
        add_line(f"Date: {sale['date']}", anchor="w")
        add_line(f"Cashier: {cashier_name}", anchor="w")
        add_line(f"Customer: {customer_name}", anchor="w")
        
        add_line("--------------------------------", font_bold)
        add_line(f"{'Item':<15} {'Qty':<5} {'Total':>9}", font_bold, anchor="w")
        add_line("--------------------------------", font_bold)
        
        subtotal = 0.0
        for item in items:
            name = item['product_name'][:14] # Trim to fit receipt limits
            qty = item['quantity']
            line_total = item['price'] * qty
            subtotal += line_total
            add_line(f"{name:<15} {qty:<5} GH₵{line_total:>8.2f}", anchor="w")
            
        add_line("--------------------------------", font_bold)
        
        total = sale['total_amount']
        tax = total - subtotal # Tax approximation difference
        
        add_line(f"Subtotal:                 GH₵{subtotal:>8.2f}", anchor="w")
        add_line(f"Tax:                      GH₵{tax:>8.2f}", anchor="w")
        add_line(f"GRAND TOTAL:              GH₵{total:>8.2f}", font_bold, anchor="w")
        add_line("--------------------------------", font_bold)
        
        add_line(f"Paid via: {sale['payment_method']}", font_bold, anchor="w")
        add_line("================================", font_bold)
        add_line("Thank you for shopping with us!")
        add_line("================================", font_bold)
