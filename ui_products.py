import customtkinter as ctk
from tkinter import messagebox, ttk
import database

class ProductsWindow(ctk.CTkToplevel):
    def __init__(self, parent):
        super().__init__(parent)
        
        self.title("POS System - 🏷️ Product Management")
        self.geometry("850x600")
        self.minsize(750, 500)
        self.after(100, lambda: self.state('zoomed'))
        
        # Ensure it stays on top of the dashboard until closed
        self.transient(parent)
        self.grab_set()

        # Layout: Left for Form, Right for Table/List
        self.form_frame = ctk.CTkFrame(self, width=300)
        self.form_frame.pack(side="left", fill="y", padx=10, pady=10)
        
        self.list_frame = ctk.CTkFrame(self)
        self.list_frame.pack(side="right", fill="both", expand=True, padx=10, pady=10)

        self.setup_form()
        self.setup_table()
        self.load_products()

    def setup_form(self):
        ctk.CTkLabel(self.form_frame, text="🏷️ Manage Product", font=ctk.CTkFont(size=22, weight="bold")).pack(pady=(20, 10))
        
        self.prod_id_var = ctk.StringVar() # Hidden field for updates

        self.name_entry = ctk.CTkEntry(self.form_frame, placeholder_text="Product Name")
        self.name_entry.pack(pady=5, padx=10, fill="x")

        self.category_entry = ctk.CTkEntry(self.form_frame, placeholder_text="Category")
        self.category_entry.pack(pady=5, padx=10, fill="x")

        self.price_entry = ctk.CTkEntry(self.form_frame, placeholder_text="Price (e.g. 10.50)")
        self.price_entry.pack(pady=5, padx=10, fill="x")

        self.quantity_entry = ctk.CTkEntry(self.form_frame, placeholder_text="Initial Quantity")
        self.quantity_entry.pack(pady=5, padx=10, fill="x")

        self.barcode_entry = ctk.CTkEntry(self.form_frame, placeholder_text="Barcode")
        self.barcode_entry.pack(pady=5, padx=10, fill="x")

        # Buttons
        self.add_btn = ctk.CTkButton(self.form_frame, text="➕ Add Product", height=40, font=ctk.CTkFont(weight="bold"), command=self.add_product)
        self.add_btn.pack(pady=10, padx=10, fill="x")

        self.update_btn = ctk.CTkButton(self.form_frame, text="💾 Update Selected", height=40, font=ctk.CTkFont(weight="bold"), command=self.update_product)
        self.update_btn.pack(pady=5, padx=10, fill="x")

        self.clear_btn = ctk.CTkButton(self.form_frame, text="🧹 Clear Form", fg_color="gray", height=40, font=ctk.CTkFont(weight="bold"), command=self.clear_form)
        self.clear_btn.pack(pady=5, padx=10, fill="x")

        self.delete_btn = ctk.CTkButton(self.form_frame, text="🗑️ Delete Selected", fg_color="#C62828", hover_color="#B71C1C", height=40, font=ctk.CTkFont(weight="bold"), command=self.delete_product)
        self.delete_btn.pack(side="bottom", pady=20, padx=10, fill="x")

    def setup_table(self):
        # Top bar for search
        self.search_frame = ctk.CTkFrame(self.list_frame, fg_color="transparent")
        self.search_frame.pack(fill="x", pady=5)
        
        self.search_entry = ctk.CTkEntry(self.search_frame, placeholder_text="Search by name or barcode...")
        self.search_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))
        
        self.search_btn = ctk.CTkButton(self.search_frame, text="Search", width=80, command=self.search_product)
        self.search_btn.pack(side="right")
        self.refresh_btn = ctk.CTkButton(self.search_frame, text="Refresh", width=80, command=self.load_products)
        self.refresh_btn.pack(side="right", padx=5)

        # Treeview Configuration
        columns = ("ID", "Name", "Category", "Price", "Qty", "Barcode")
        self.tree = ttk.Treeview(self.list_frame, columns=columns, show="headings")
        
        for col in columns:
            self.tree.heading(col, text=col)
            # Adjust column width based on expected content
            width = 120 if col in ("Name", "Barcode") else 80
            self.tree.column(col, width=width)
            
        self.tree.pack(fill="both", expand=True, pady=10)
        self.tree.bind("<<TreeviewSelect>>", self.on_tree_select)

    def load_products(self, search_query=None):
        # Clear existing entries
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        conn = database.get_connection()
        cursor = conn.cursor()
        
        if search_query:
            query = f"%{search_query}%"
            cursor.execute("SELECT * FROM Products WHERE product_name LIKE ? OR barcode LIKE ?", (query, query))
        else:
            cursor.execute("SELECT * FROM Products")
            
        rows = cursor.fetchall()
        for row in rows:
            self.tree.insert("", "end", values=(
                row['product_id'], 
                row['product_name'], 
                row['category'], 
                f"{row['price']:.2f}", 
                row['quantity'], 
                row['barcode'] if row['barcode'] else ""
            ))
        conn.close()

    def search_product(self):
        query = self.search_entry.get()
        self.load_products(query)

    def add_product(self):
        name = self.name_entry.get()
        category = self.category_entry.get()
        barcode = self.barcode_entry.get()
        
        try:
            price = float(self.price_entry.get())
            qty = int(self.quantity_entry.get() or "0")
        except ValueError:
            messagebox.showerror("Invalid Input", "Price must be a valid number and Quantity must be an integer.")
            return
            
        if not name.strip() or price <= 0:
            messagebox.showerror("Error", "Product Name and a valid positive Price are required.")
            return

        conn = database.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('''
                INSERT INTO Products (product_name, category, price, quantity, barcode)
                VALUES (?, ?, ?, ?, ?)
            ''', (name, category, price, qty, barcode))
            conn.commit()
            messagebox.showinfo("Success", "Product added successfully!")
            self.clear_form()
            self.load_products()
        except Exception as e:
            messagebox.showerror("Database Error", f"An error occurred: {e}")
        finally:
            conn.close()

    def update_product(self):
        prod_id = self.prod_id_var.get()
        if not prod_id:
            messagebox.showerror("Error", "No product selected for update.")
            return
            
        name = self.name_entry.get()
        category = self.category_entry.get()
        barcode = self.barcode_entry.get()
        
        try:
            price = float(self.price_entry.get())
            qty = int(self.quantity_entry.get() or "0")
        except ValueError:
            messagebox.showerror("Invalid Input", "Price must be a valid number and Quantity must be an integer.")
            return

        conn = database.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('''
                UPDATE Products SET product_name=?, category=?, price=?, quantity=?, barcode=?
                WHERE product_id=?
            ''', (name, category, price, qty, barcode, prod_id))
            conn.commit()
            messagebox.showinfo("Success", "Product updated successfully!")
            self.clear_form()
            self.load_products()
        except Exception as e:
            messagebox.showerror("Database Error", f"An error occurred: {e}")
        finally:
            conn.close()

    def delete_product(self):
        prod_id = self.prod_id_var.get()
        if not prod_id:
            messagebox.showerror("Error", "No product selected to delete.")
            return
            
        if messagebox.askyesno("Confirm", "Are you sure you want to delete this product?"):
            conn = database.get_connection()
            cursor = conn.cursor()
            cursor.execute("DELETE FROM Products WHERE product_id=?", (prod_id,))
            conn.commit()
            conn.close()
            
            messagebox.showinfo("Success", "Product deleted!")
            self.clear_form()
            self.load_products()

    def on_tree_select(self, event):
        selected = self.tree.selection()
        if selected:
            item = self.tree.item(selected[0])
            values = item['values']
            
            self.clear_form()
            self.prod_id_var.set(values[0])
            self.name_entry.insert(0, values[1])
            self.category_entry.insert(0, values[2] if str(values[2]) != "None" else "")
            self.price_entry.insert(0, values[3])
            self.quantity_entry.insert(0, values[4])
            
            barcode = values[5] if str(values[5]) != "None" else ""
            self.barcode_entry.insert(0, barcode)

    def clear_form(self):
        self.prod_id_var.set("")
        self.name_entry.delete(0, "end")
        self.category_entry.delete(0, "end")
        self.price_entry.delete(0, "end")
        self.quantity_entry.delete(0, "end")
        self.barcode_entry.delete(0, "end")
