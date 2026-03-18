import customtkinter as ctk
from tkinter import messagebox, ttk
import database

LOW_STOCK_THRESHOLD = 10

class InventoryWindow(ctk.CTkToplevel):
    def __init__(self, parent):
        super().__init__(parent)
        
        self.title("POS System - 📦 Inventory Management")
        self.geometry("850x600")
        self.minsize(750, 500)
        self.after(100, lambda: self.state('zoomed'))
        
        self.transient(parent)
        self.grab_set()

        # Layout: Left for Adjustment Form, Right for Inventory Status
        self.form_frame = ctk.CTkFrame(self, width=300)
        self.form_frame.pack(side="left", fill="y", padx=10, pady=10)
        
        self.list_frame = ctk.CTkFrame(self)
        self.list_frame.pack(side="right", fill="both", expand=True, padx=10, pady=10)

        self.setup_form()
        self.setup_table()
        self.load_inventory()

    def setup_form(self):
        ctk.CTkLabel(self.form_frame, text="📦 Stock Adjustment", font=ctk.CTkFont(size=22, weight="bold")).pack(pady=(20, 10))
        
        self.prod_id_var = ctk.StringVar()
        self.prod_name_var = ctk.StringVar()
        
        ctk.CTkLabel(self.form_frame, text="Selected Product:").pack(pady=(10, 0), anchor="w", padx=10)
        self.selected_label = ctk.CTkLabel(self.form_frame, textvariable=self.prod_name_var, text_color="green", wraplength=250)
        self.selected_label.pack(pady=5, anchor="w", padx=10)

        self.amount_entry = ctk.CTkEntry(self.form_frame, placeholder_text="Amount (e.g. +50 or -5)")
        self.amount_entry.pack(pady=10, padx=10, fill="x")

        self.reason_entry = ctk.CTkEntry(self.form_frame, placeholder_text="Reason (e.g. Supplier Restock)")
        self.reason_entry.pack(pady=10, padx=10, fill="x")

        self.adjust_btn = ctk.CTkButton(self.form_frame, text="✅ Apply Adjustment", height=40, font=ctk.CTkFont(weight="bold"), command=self.apply_adjustment)
        self.adjust_btn.pack(pady=20, padx=10, fill="x")
        
        self.clear_btn = ctk.CTkButton(self.form_frame, text="🧹 Clear Selection", fg_color="gray", height=40, font=ctk.CTkFont(weight="bold"), command=self.clear_form)
        self.clear_btn.pack(pady=5, padx=10, fill="x")

    def setup_table(self):
        # Top bar for filtering
        self.filter_frame = ctk.CTkFrame(self.list_frame, fg_color="transparent")
        self.filter_frame.pack(fill="x", pady=5)
        
        self.show_low_stock_var = ctk.BooleanVar(value=False)
        self.low_stock_cb = ctk.CTkCheckBox(self.filter_frame, text="Show Low Stock Only", variable=self.show_low_stock_var, command=self.load_inventory)
        self.low_stock_cb.pack(side="left", padx=10)
        
        self.refresh_btn = ctk.CTkButton(self.filter_frame, text="Refresh", width=80, command=self.load_inventory)
        self.refresh_btn.pack(side="right", padx=10)

        # Treeview Configuration
        columns = ("ID", "Name", "Category", "Qty", "Status")
        self.tree = ttk.Treeview(self.list_frame, columns=columns, show="headings")
        
        for col in columns:
            self.tree.heading(col, text=col)
            width = 120 if col == "Name" else 80
            self.tree.column(col, width=width)
            
        self.tree.pack(fill="both", expand=True, pady=10)
        self.tree.bind("<<TreeviewSelect>>", self.on_tree_select)

    def load_inventory(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        conn = database.get_connection()
        cursor = conn.cursor()
        
        if self.show_low_stock_var.get():
            cursor.execute("SELECT * FROM Products WHERE quantity <= ?", (LOW_STOCK_THRESHOLD,))
        else:
            cursor.execute("SELECT * FROM Products")
            
        rows = cursor.fetchall()
        for row in rows:
            qty = row['quantity']
            status = "Low Stock" if qty <= LOW_STOCK_THRESHOLD else "OK"
            self.tree.insert("", "end", values=(
                row['product_id'], 
                row['product_name'], 
                row['category'], 
                qty, 
                status
            ))
        conn.close()

    def on_tree_select(self, event):
        selected = self.tree.selection()
        if selected:
            item = self.tree.item(selected[0])
            values = item['values']
            
            self.prod_id_var.set(values[0])
            self.prod_name_var.set(f"#{values[0]} - {values[1]}")
            
    def clear_form(self):
        self.prod_id_var.set("")
        self.prod_name_var.set("")
        self.amount_entry.delete(0, "end")
        self.reason_entry.delete(0, "end")

    def apply_adjustment(self):
        prod_id = self.prod_id_var.get()
        if not prod_id:
            messagebox.showerror("Error", "Please select a product from the list.")
            return
            
        amount_str = self.amount_entry.get()
        reason = self.reason_entry.get()
        
        try:
            amount = int(amount_str)
        except ValueError:
            messagebox.showerror("Invalid Input", "Adjustment amount must be a valid integer (e.g. 10 or -5).")
            return
            
        if amount == 0:
            messagebox.showerror("Error", "Adjustment amount cannot be zero.")
            return
            
        if not reason.strip():
            messagebox.showerror("Error", "Please provide a reason for the adjustment.")
            return

        conn = database.get_connection()
        cursor = conn.cursor()
        try:
            # First get current quantity
            cursor.execute("SELECT quantity FROM Products WHERE product_id=?", (prod_id,))
            current_qty = cursor.fetchone()['quantity']
            new_qty = current_qty + amount
            
            if new_qty < 0:
                messagebox.showerror("Error", f"Cannot adjust stock below 0. Current stock is {current_qty}.")
                return
            
            # Update Products Table
            cursor.execute("UPDATE Products SET quantity=? WHERE product_id=?", (new_qty, prod_id))
            
            # Log into Inventory Table
            cursor.execute('''
                INSERT INTO Inventory (product_id, change_amount, reason)
                VALUES (?, ?, ?)
            ''', (prod_id, amount, reason))
            
            conn.commit()
            messagebox.showinfo("Success", f"Stock adjusted successfully! New stock is {new_qty}.")
            self.clear_form()
            self.load_inventory()
            
        except Exception as e:
            messagebox.showerror("Database Error", f"An error occurred: {e}")
            conn.rollback()
        finally:
            conn.close()

# Helper function specifically for Sales Module (Module 5) to deduct stock securely inside a transaction
def helper_deduct_stock(product_id, quantity_sold, cursor):
    cursor.execute("SELECT quantity FROM Products WHERE product_id=?", (product_id,))
    row = cursor.fetchone()
    if not row:
        raise ValueError(f"Product ID {product_id} not found.")
        
    current_qty = row['quantity']
    if current_qty < quantity_sold:
        raise ValueError(f"Insufficient stock for Product ID {product_id}. Available: {current_qty}")
        
    new_qty = current_qty - quantity_sold
    cursor.execute("UPDATE Products SET quantity=? WHERE product_id=?", (new_qty, product_id))
    
    # Log the sale deduction in Inventory
    cursor.execute('''
        INSERT INTO Inventory (product_id, change_amount, reason)
        VALUES (?, ?, ?)
    ''', (product_id, -quantity_sold, "Sale POS Deduction"))
