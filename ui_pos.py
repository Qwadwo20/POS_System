import customtkinter as ctk
from tkinter import messagebox, ttk
import database
import time

TAX_RATE = 0.05 # 5% VAT (Configurable)

class POSWindow(ctk.CTkToplevel):
    def __init__(self, parent, user_data):
        super().__init__(parent)
        
        self.user_data = user_data
        self.title("POS System - 🛒 Cashier Terminal")
        self.geometry("1050x700")
        self.minsize(950, 600)
        self.after(100, lambda: self.state('zoomed'))
        
        self.transient(parent)
        self.grab_set()

        self.cart = [] # List of dicts: {'product_id': int, 'name': str, 'price': float, 'quantity': int}

        # Layout: Left for Product Search & List, Right for Cart & Checkout
        self.left_frame = ctk.CTkFrame(self, width=450)
        self.left_frame.pack(side="left", fill="both", expand=True, padx=10, pady=10)
        
        self.right_frame = ctk.CTkFrame(self, width=400)
        self.right_frame.pack(side="right", fill="both", expand=False, padx=10, pady=10)
        self.right_frame.pack_propagate(False)

        self.setup_products_section()
        self.setup_cart_section()
        
        self.load_products()

    def setup_products_section(self):
        ctk.CTkLabel(self.left_frame, text="🏷️ Products & Barcode Input", font=ctk.CTkFont(size=20, weight="bold")).pack(pady=(20, 10))
        
        # Search/Barcode
        self.search_frame = ctk.CTkFrame(self.left_frame, fg_color="transparent")
        self.search_frame.pack(fill="x", padx=10, pady=5)
        
        self.search_entry = ctk.CTkEntry(self.search_frame, placeholder_text="Scan Barcode or Search Name...", height=40)
        self.search_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))
        self.search_entry.bind('<Return>', self.search_product) # Map Enter key to rapid search/add
        
        self.search_btn = ctk.CTkButton(self.search_frame, text="Search / Add", width=80, height=40, command=self.search_product)
        self.search_btn.pack(side="right")

        # Products Table
        columns = ("ID", "Name", "Price", "Stock", "Barcode")
        self.tree_prod = ttk.Treeview(self.left_frame, columns=columns, show="headings")
        for col in columns:
            self.tree_prod.heading(col, text=col)
            width = 150 if col == "Name" else 70
            self.tree_prod.column(col, width=width)
            
        self.tree_prod.pack(fill="both", expand=True, padx=10, pady=10)
        self.tree_prod.bind("<Double-1>", lambda e: self.add_selected_to_cart()) # Double click to add
        
        self.add_to_cart_btn = ctk.CTkButton(self.left_frame, text="➕ Add Selected to Cart", height=40, font=ctk.CTkFont(weight="bold"), command=self.add_selected_to_cart)
        self.add_to_cart_btn.pack(pady=10, padx=10, fill="x")

    def setup_cart_section(self):
        ctk.CTkLabel(self.right_frame, text="🛒 Current Cart", font=ctk.CTkFont(size=20, weight="bold")).pack(pady=(20, 10))
        
        # Cart Table
        columns = ("Name", "Price", "Qty", "Subtotal")
        self.tree_cart = ttk.Treeview(self.right_frame, columns=columns, show="headings", height=12)
        for col in columns:
            self.tree_cart.heading(col, text=col)
            width = 120 if col == "Name" else 60
            self.tree_cart.column(col, width=width)
            
        self.tree_cart.pack(fill="both", expand=True, padx=10, pady=5)
        
        # Remove/Qty Adjust
        cart_controls = ctk.CTkFrame(self.right_frame, fg_color="transparent")
        cart_controls.pack(fill="x", padx=10, pady=5)
        
        self.remove_item_btn = ctk.CTkButton(cart_controls, text="🗑️ Remove Selected", fg_color="#C62828", hover_color="#B71C1C", command=self.remove_from_cart)
        self.remove_item_btn.pack(side="left", fill="x", expand=True, padx=(0, 5))
        
        self.clear_cart_btn = ctk.CTkButton(cart_controls, text="🧹 Clear Cart", fg_color="gray", hover_color="darkgray", command=self.clear_cart)
        self.clear_cart_btn.pack(side="right", fill="x", expand=True, padx=(5, 0))

        # Totals Display
        self.totals_frame = ctk.CTkFrame(self.right_frame, corner_radius=10, fg_color="#1a1a1a")
        self.totals_frame.pack(fill="x", padx=10, pady=10)
        
        self.subtotal_var = ctk.StringVar(value="Subtotal: GH₵0.00")
        self.tax_var = ctk.StringVar(value=f"Tax ({int(TAX_RATE*100)}%): GH₵0.00")
        self.total_var = ctk.StringVar(value="TOTAL DUE: GH₵0.00")

        ctk.CTkLabel(self.totals_frame, textvariable=self.subtotal_var, font=ctk.CTkFont(size=14)).pack(anchor="e", padx=15, pady=2)
        ctk.CTkLabel(self.totals_frame, textvariable=self.tax_var, font=ctk.CTkFont(size=14)).pack(anchor="e", padx=15, pady=2)
        
        # Separator Line
        ctk.CTkFrame(self.totals_frame, height=2, fg_color="gray").pack(fill="x", padx=15, pady=5)
        
        ctk.CTkLabel(self.totals_frame, textvariable=self.total_var, font=ctk.CTkFont(size=22, weight="bold"), text_color="#00C853").pack(anchor="e", padx=15, pady=10)

        # Payment Type
        payment_frame = ctk.CTkFrame(self.right_frame, fg_color="transparent")
        payment_frame.pack(fill="x", padx=10, pady=5)
        
        ctk.CTkLabel(payment_frame, text="Payment Method:", font=ctk.CTkFont(weight="bold")).pack(side="left")
        self.payment_method_var = ctk.StringVar(value="Cash")
        self.payment_dropdown = ctk.CTkOptionMenu(payment_frame, variable=self.payment_method_var, values=["Cash", "Credit Card", "Mobile Money"])
        self.payment_dropdown.pack(side="left", fill="x", expand=True, padx=(10, 10))
        
        self.customer_id_var = ctk.StringVar()
        self.customer_entry = ctk.CTkEntry(payment_frame, textvariable=self.customer_id_var, placeholder_text="Cust. ID (Optional)", width=130)
        self.customer_entry.pack(side="right")

        # Checkout Button
        self.checkout_btn = ctk.CTkButton(self.right_frame, text="💳 CONFIRM PAYMENT", fg_color="#006400", hover_color="#004d00", font=ctk.CTkFont(size=18, weight="bold"), height=50, command=self.checkout)
        self.checkout_btn.pack(side="bottom", fill="x", padx=10, pady=20)

    def load_products(self, search_query=None):
        for item in self.tree_prod.get_children():
            self.tree_prod.delete(item)
            
        conn = database.get_connection()
        cursor = conn.cursor()
        
        if search_query:
            query = f"%{search_query}%"
            # Exact barcode match priority
            cursor.execute("SELECT * FROM Products WHERE barcode = ?", (search_query,))
            exact_match = cursor.fetchone()
            
            if exact_match and len(self.tree_prod.get_children()) == 0:
                rows = [exact_match]
            else:
                cursor.execute("SELECT * FROM Products WHERE product_name LIKE ? OR barcode LIKE ?", (query, query))
                rows = cursor.fetchall()
        else:
            cursor.execute("SELECT * FROM Products")
            rows = cursor.fetchall()
            
        for row in rows:
            self.tree_prod.insert("", "end", values=(
                row['product_id'], 
                row['product_name'], 
                f"{row['price']:.2f}",
                row['quantity'], 
                row['barcode'] if row['barcode'] else ""
            ))
        conn.close()

    def search_product(self, event=None):
        query = self.search_entry.get().strip()
        
        # Check if it matches an exact barcode first
        if query:
            conn = database.get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM Products WHERE barcode = ?", (query,))
            exact = cursor.fetchone()
            conn.close()
            
            if exact:
                # Auto-add to cart for rapid scanning
                self._add_item_to_cart(exact['product_id'], exact['product_name'], float(exact['price']), int(exact['quantity']))
                self.search_entry.delete(0, "end")
                self.load_products()
                return

        self.load_products(query)

    def add_selected_to_cart(self):
        selected = self.tree_prod.selection()
        if not selected:
            messagebox.showwarning("Warning", "Select a product from the list first.")
            return
            
        item = self.tree_prod.item(selected[0])
        values = item['values']
        
        prod_id = values[0]
        name = values[1]
        price = float(values[2])
        stock = int(values[3])
        
        self._add_item_to_cart(prod_id, name, price, stock)

    def _add_item_to_cart(self, prod_id, name, price, available_stock):
        if available_stock < 1:
            messagebox.showerror("Out of Stock", f"'{name}' is out of stock!")
            return

        # Check if already in cart
        for item in self.cart:
            if item['product_id'] == prod_id:
                if item['quantity'] + 1 > available_stock:
                    messagebox.showerror("Stock Error", f"Cannot add more '{name}'. Only {available_stock} in inventory.")
                    return
                item['quantity'] += 1
                self.refresh_cart()
                return
                
        # New item
        self.cart.append({
            'product_id': prod_id,
            'name': name,
            'price': price,
            'quantity': 1
        })
        self.refresh_cart()

    def remove_from_cart(self):
        selected = self.tree_cart.selection()
        if not selected:
            messagebox.showwarning("Warning", "Select an item from the cart to remove.")
            return
            
        item_idx = self.tree_cart.index(selected[0])
        del self.cart[item_idx]
        self.refresh_cart()

    def clear_cart(self):
        self.cart = []
        self.refresh_cart()
        self.search_entry.delete(0, "end")
        self.load_products()

    def refresh_cart(self):
        for item in self.tree_cart.get_children():
            self.tree_cart.delete(item)
            
        subtotal = 0.0
        for item in self.cart:
            item_subtotal = item['price'] * item['quantity']
            subtotal += item_subtotal
            self.tree_cart.insert("", "end", values=(
                item['name'],
                f"{item['price']:.2f}",
                item['quantity'],
                f"{item_subtotal:.2f}"
            ))
            
        tax = subtotal * TAX_RATE
        total = subtotal + tax
        
        self.subtotal_var.set(f"Subtotal: GH₵{subtotal:.2f}")
        self.tax_var.set(f"Tax ({int(TAX_RATE*100)}%): GH₵{tax:.2f}")
        self.total_var.set(f"TOTAL DUE: GH₵{total:.2f}")
        
        self.current_total = total

    def checkout(self):
        if not self.cart:
            messagebox.showerror("Error", "Your shopping cart is empty!")
            return
            
        payment_method = self.payment_method_var.get()
        user_id = self.user_data.get('user_id') 
        
        if messagebox.askyesno("Confirm Checkout", f"Total is GH₵{self.current_total:.2f}\nConfirm payment via {payment_method}?"):
            conn = database.get_connection()
            cursor = conn.cursor()
            
            try:
                cust_id = self.customer_id_var.get().strip()
                if not cust_id: cust_id = None
                
                # 1. Create Sale Record 
                cursor.execute('''
                    INSERT INTO Sales (user_id, customer_id, total_amount, payment_method)
                    VALUES (?, ?, ?, ?)
                ''', (user_id, cust_id, self.current_total, payment_method))
                sale_id = cursor.lastrowid
                
                # Assign Loyalty Points (1 Pt per GH₵10 spent)
                if cust_id:
                    pts_earned = int(self.current_total // 10)
                    if pts_earned > 0:
                        cursor.execute("UPDATE Customers SET loyalty_points = loyalty_points + ? WHERE customer_id=?", (pts_earned, cust_id))
                
                # 2. Add Sales Items & Deduct Inventory
                for item in self.cart:
                    cursor.execute("SELECT quantity FROM Products WHERE product_id=?", (item['product_id'],))
                    row = cursor.fetchone()
                    if not row:
                        raise ValueError(f"Product ID {item['product_id']} not found.")
                        
                    current_qty = row['quantity']
                    
                    if current_qty < item['quantity']:
                        raise ValueError(f"Insufficient stock for '{item['name']}'. Available: {current_qty}")
                        
                    new_qty = current_qty - item['quantity']
                    cursor.execute("UPDATE Products SET quantity=? WHERE product_id=?", (new_qty, item['product_id']))
                    
                    # Log in Sales_Items
                    cursor.execute('''
                        INSERT INTO Sales_Items (sale_id, product_id, quantity, price)
                        VALUES (?, ?, ?, ?)
                    ''', (sale_id, item['product_id'], item['quantity'], item['price']))
                    
                    # Log in Inventory
                    cursor.execute('''
                        INSERT INTO Inventory (product_id, change_amount, reason)
                        VALUES (?, ?, ?)
                    ''', (item['product_id'], -item['quantity'], f"Sale Invoice #{sale_id}"))
                    
                # 3. Add to Payments History
                cursor.execute('''
                    INSERT INTO Payments (sale_id, amount, payment_method)
                    VALUES (?, ?, ?)
                ''', (sale_id, self.current_total, payment_method))
                
                conn.commit()
                messagebox.showinfo("Payment Successful", f"Transaction #{sale_id} completed successfully!\nGenerating Receipt...")
                
                from ui_receipt import ReceiptWindow
                ReceiptWindow(self, sale_id)
                
                self.clear_cart()
                
            except Exception as e:
                conn.rollback() # VERY important to rollback partial success
                messagebox.showerror("Checkout Failed", f"Transaction rolled back. Error: {e}")
            finally:
                conn.close()
