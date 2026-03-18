import customtkinter as ctk
from tkinter import messagebox, ttk
import database

class CustomersWindow(ctk.CTkToplevel):
    def __init__(self, parent):
        super().__init__(parent)
        
        self.title("POS System - 👥 Customer Management")
        self.geometry("950x600")
        self.minsize(800, 500)
        self.after(100, lambda: self.state('zoomed'))
        
        self.transient(parent)
        self.grab_set()

        self.form_frame = ctk.CTkFrame(self, width=320)
        self.form_frame.pack(side="left", fill="y", padx=10, pady=10)
        
        self.list_frame = ctk.CTkFrame(self)
        self.list_frame.pack(side="right", fill="both", expand=True, padx=10, pady=10)

        self.setup_form()
        self.setup_table()
        self.load_customers()

    def setup_form(self):
        ctk.CTkLabel(self.form_frame, text="👥 Manage Customers", font=ctk.CTkFont(size=22, weight="bold")).pack(pady=(20, 10))
        
        self.cust_id_var = ctk.StringVar()

        self.name_entry = ctk.CTkEntry(self.form_frame, placeholder_text="Full Name")
        self.name_entry.pack(pady=5, padx=10, fill="x")

        self.phone_entry = ctk.CTkEntry(self.form_frame, placeholder_text="Phone Number")
        self.phone_entry.pack(pady=5, padx=10, fill="x")

        self.email_entry = ctk.CTkEntry(self.form_frame, placeholder_text="Email Address")
        self.email_entry.pack(pady=5, padx=10, fill="x")

        self.address_entry = ctk.CTkEntry(self.form_frame, placeholder_text="Physical Address")
        self.address_entry.pack(pady=5, padx=10, fill="x")

        self.points_entry = ctk.CTkEntry(self.form_frame, placeholder_text="Loyalty Points (Manually Adjust)")
        self.points_entry.pack(pady=5, padx=10, fill="x")

        self.add_btn = ctk.CTkButton(self.form_frame, text="➕ Register Customer", height=40, font=ctk.CTkFont(weight="bold"), command=self.add_customer)
        self.add_btn.pack(pady=10, padx=10, fill="x")

        self.update_btn = ctk.CTkButton(self.form_frame, text="💾 Update Details", height=40, font=ctk.CTkFont(weight="bold"), command=self.update_customer)
        self.update_btn.pack(pady=5, padx=10, fill="x")
        
        self.history_btn = ctk.CTkButton(self.form_frame, text="📜 View Purchase History", fg_color="#F57C00", hover_color="#E65100", height=40, font=ctk.CTkFont(weight="bold"), command=self.view_history)
        self.history_btn.pack(pady=10, padx=10, fill="x")

        self.clear_btn = ctk.CTkButton(self.form_frame, text="🧹 Clear Form", fg_color="gray", height=40, font=ctk.CTkFont(weight="bold"), command=self.clear_form)
        self.clear_btn.pack(pady=20, padx=10, fill="x")

    def setup_table(self):
        self.search_frame = ctk.CTkFrame(self.list_frame, fg_color="transparent")
        self.search_frame.pack(fill="x", pady=5)
        
        self.search_entry = ctk.CTkEntry(self.search_frame, placeholder_text="Search by name, email or phone...", height=35)
        self.search_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))
        
        self.search_btn = ctk.CTkButton(self.search_frame, text="Search", width=80, height=35, command=self.search_customer)
        self.search_btn.pack(side="right")
        self.refresh_btn = ctk.CTkButton(self.search_frame, text="Refresh", width=80, height=35, command=self.load_customers)
        self.refresh_btn.pack(side="right", padx=5)

        columns = ("ID", "Name", "Phone", "Email", "Points")
        self.tree = ttk.Treeview(self.list_frame, columns=columns, show="headings")
        
        for col in columns:
            self.tree.heading(col, text=col)
            width = 150 if col in ("Name", "Email") else 80
            self.tree.column(col, width=width)
            
        self.tree.pack(fill="both", expand=True, pady=10)
        self.tree.bind("<<TreeviewSelect>>", self.on_tree_select)

    def load_customers(self, search_query=None):
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        conn = database.get_connection()
        cursor = conn.cursor()
        
        if search_query:
            query = f"%{search_query}%"
            cursor.execute("SELECT * FROM Customers WHERE name LIKE ? OR phone_number LIKE ? OR email LIKE ?", (query, query, query))
        else:
            cursor.execute("SELECT * FROM Customers")
            
        rows = cursor.fetchall()
        for row in rows:
            self.tree.insert("", "end", values=(
                row['customer_id'], 
                row['name'], 
                row['phone_number'] if row['phone_number'] else "",
                row['email'] if row['email'] else "",
                row['loyalty_points']
            ))
        conn.close()

    def search_customer(self):
        query = self.search_entry.get().strip()
        self.load_customers(query)

    def add_customer(self):
        name = self.name_entry.get()
        phone = self.phone_entry.get()
        email = self.email_entry.get()
        address = self.address_entry.get()
        pts_str = self.points_entry.get()
        
        if not name.strip():
            messagebox.showerror("Error", "Name is required to register a customer.")
            return
            
        pts = 0
        if pts_str:
            try:
                pts = int(pts_str)
            except ValueError:
                messagebox.showerror("Error", "Loyalty points must be an integer.")
                return

        conn = database.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('''
                INSERT INTO Customers (name, phone_number, email, address, loyalty_points)
                VALUES (?, ?, ?, ?, ?)
            ''', (name, phone, email, address, pts))
            conn.commit()
            messagebox.showinfo("Success", "Customer registered successfully!")
            self.clear_form()
            self.load_customers()
        except Exception as e:
            messagebox.showerror("Error", str(e))
        finally:
            conn.close()

    def update_customer(self):
        cust_id = self.cust_id_var.get()
        if not cust_id:
            messagebox.showerror("Error", "Select a customer to update.")
            return
            
        name = self.name_entry.get()
        phone = self.phone_entry.get()
        email = self.email_entry.get()
        address = self.address_entry.get()
        pts_str = self.points_entry.get()
        
        pts = 0
        if pts_str:
            try:
                pts = int(pts_str)
            except ValueError:
                messagebox.showerror("Error", "Loyalty points must be an integer.")
                return

        conn = database.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('''
                UPDATE Customers SET name=?, phone_number=?, email=?, address=?, loyalty_points=?
                WHERE customer_id=?
            ''', (name, phone, email, address, pts, cust_id))
            conn.commit()
            messagebox.showinfo("Success", "Customer updated!")
            self.clear_form()
            self.load_customers()
        except Exception as e:
            messagebox.showerror("Error", str(e))
        finally:
            conn.close()

    def view_history(self):
        cust_id = self.cust_id_var.get()
        if not cust_id:
            messagebox.showerror("Error", "Select a customer to view their history.")
            return
            
        conn = database.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT sale_id, date, total_amount, payment_method FROM Sales WHERE customer_id=? ORDER BY date DESC", (cust_id,))
        sales = cursor.fetchall()
        
        # Additionally fetch basic stats
        cursor.execute("SELECT SUM(total_amount) as total_spent, COUNT(*) as visit_count FROM Sales WHERE customer_id=?", (cust_id,))
        stats = cursor.fetchone()
        conn.close()
        
        if not sales:
            messagebox.showinfo("History", "No purchase history found for this customer.")
            return
            
        history_win = ctk.CTkToplevel(self)
        history_win.title(f"Purchase History - {self.name_entry.get()}")
        history_win.geometry("550x400")
        
        # Stats Banner
        spent = stats['total_spent'] if stats['total_spent'] else 0
        visits = stats['visit_count'] if stats['visit_count'] else 0
        ctk.CTkLabel(history_win, text=f"Total Visits: {visits} | Total Spent: GH₵{spent:.2f}", font=ctk.CTkFont(weight="bold", size=14)).pack(pady=10)

        columns = ("Invoice ID", "Date", "Total", "Payment Method")
        tree = ttk.Treeview(history_win, columns=columns, show="headings")
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=120)
        tree.pack(fill="both", expand=True, padx=10, pady=10)
        
        for sale in sales:
            tree.insert("", "end", values=(
                f"#{sale['sale_id']}",
                sale['date'],
                f"GH₵{sale['total_amount']:.2f}",
                sale['payment_method']
            ))

    def on_tree_select(self, event):
        selected = self.tree.selection()
        if selected:
            item = self.tree.item(selected[0])
            values = item['values']
            
            self.clear_form()
            self.cust_id_var.set(values[0])
            self.name_entry.insert(0, values[1])
            self.phone_entry.insert(0, values[2] if str(values[2]) != "None" else "")
            self.email_entry.insert(0, values[3] if str(values[3]) != "None" else "")
            
            # Since address is not in Treeview to save space, fetch it
            conn = database.get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT address, loyalty_points FROM Customers WHERE customer_id=?", (values[0],))
            row = cursor.fetchone()
            conn.close()
            
            if row:
                self.address_entry.insert(0, row['address'] if row['address'] else "")
                self.points_entry.insert(0, row['loyalty_points'])

    def clear_form(self):
        self.cust_id_var.set("")
        self.name_entry.delete(0, "end")
        self.phone_entry.delete(0, "end")
        self.email_entry.delete(0, "end")
        self.address_entry.delete(0, "end")
        self.points_entry.delete(0, "end")
