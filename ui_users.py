import customtkinter as ctk
from tkinter import messagebox, ttk
import database
import hashlib

class UsersWindow(ctk.CTkToplevel):
    def __init__(self, parent):
        super().__init__(parent)
        
        self.title("POS System - ⚙️ System Users")
        self.geometry("850x550")
        self.minsize(750, 500)
        self.after(100, lambda: self.state('zoomed'))
        
        self.transient(parent)
        self.grab_set()

        self.form_frame = ctk.CTkFrame(self, width=300)
        self.form_frame.pack(side="left", fill="y", padx=10, pady=10)
        
        self.list_frame = ctk.CTkFrame(self)
        self.list_frame.pack(side="right", fill="both", expand=True, padx=10, pady=10)

        self.setup_form()
        self.setup_table()
        self.load_users()

    def setup_form(self):
        ctk.CTkLabel(self.form_frame, text="⚙️ Manage System Users", font=ctk.CTkFont(size=22, weight="bold")).pack(pady=(20, 10))
        
        self.user_id_var = ctk.StringVar()

        self.username_entry = ctk.CTkEntry(self.form_frame, placeholder_text="Username")
        self.username_entry.pack(pady=5, padx=10, fill="x")

        self.password_entry = ctk.CTkEntry(self.form_frame, placeholder_text="Password (leave blank to keep current)", show="*")
        self.password_entry.pack(pady=5, padx=10, fill="x")

        ctk.CTkLabel(self.form_frame, text="Role:").pack(pady=(5, 0), padx=10, anchor="w")
        self.role_var = ctk.StringVar(value="Cashier")
        self.role_dropdown = ctk.CTkOptionMenu(self.form_frame, variable=self.role_var, values=["Admin", "Manager", "Cashier"])
        self.role_dropdown.pack(pady=5, padx=10, fill="x")

        self.add_btn = ctk.CTkButton(self.form_frame, text="➕ Add New User", height=40, font=ctk.CTkFont(weight="bold"), command=self.add_user)
        self.add_btn.pack(pady=10, padx=10, fill="x")

        self.update_btn = ctk.CTkButton(self.form_frame, text="💾 Update Selected", height=40, font=ctk.CTkFont(weight="bold"), command=self.update_user)
        self.update_btn.pack(pady=5, padx=10, fill="x")

        self.clear_btn = ctk.CTkButton(self.form_frame, text="🧹 Clear Form", fg_color="gray", height=40, font=ctk.CTkFont(weight="bold"), command=self.clear_form)
        self.clear_btn.pack(pady=5, padx=10, fill="x")

        self.delete_btn = ctk.CTkButton(self.form_frame, text="🗑️ Delete Selected", fg_color="#C62828", hover_color="#B71C1C", height=40, font=ctk.CTkFont(weight="bold"), command=self.delete_user)
        self.delete_btn.pack(side="bottom", pady=20, padx=10, fill="x")

    def setup_table(self):
        columns = ("User ID", "Username", "Role")
        self.tree = ttk.Treeview(self.list_frame, columns=columns, show="headings")
        
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=100)
            
        self.tree.pack(fill="both", expand=True, pady=10)
        self.tree.bind("<<TreeviewSelect>>", self.on_tree_select)

    def load_users(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        conn = database.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT user_id, username, role FROM Users")
        
        rows = cursor.fetchall()
        for row in rows:
            self.tree.insert("", "end", values=(row['user_id'], row['username'], row['role']))
        conn.close()

    def add_user(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get()
        role = self.role_var.get()
        
        if not username or not password:
            messagebox.showerror("Error", "Username and Password are required for new users.")
            return

        pw_hash = hashlib.sha256(password.encode()).hexdigest()

        conn = database.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('''
                INSERT INTO Users (username, password_hash, role)
                VALUES (?, ?, ?)
            ''', (username, pw_hash, role))
            conn.commit()
            messagebox.showinfo("Success", f"User '{username}' added successfully!")
            self.clear_form()
            self.load_users()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to add user. They might already exist.\nDetails: {e}")
        finally:
            conn.close()

    def update_user(self):
        user_id = self.user_id_var.get()
        if not user_id:
            messagebox.showerror("Error", "Select a user to update.")
            return
            
        username = self.username_entry.get().strip()
        password = self.password_entry.get()
        role = self.role_var.get()
        
        if not username:
            messagebox.showerror("Error", "Username cannot be empty.")
            return

        conn = database.get_connection()
        cursor = conn.cursor()
        try:
            if password:
                pw_hash = hashlib.sha256(password.encode()).hexdigest()
                cursor.execute("UPDATE Users SET username=?, password_hash=?, role=? WHERE user_id=?", (username, pw_hash, role, user_id))
            else:
                cursor.execute("UPDATE Users SET username=?, role=? WHERE user_id=?", (username, role, user_id))
                
            conn.commit()
            messagebox.showinfo("Success", "User updated!")
            self.clear_form()
            self.load_users()
        except Exception as e:
            messagebox.showerror("Error", str(e))
        finally:
            conn.close()

    def delete_user(self):
        user_id = self.user_id_var.get()
        if not user_id:
            messagebox.showerror("Error", "Select a user to delete.")
            return
            
        if messagebox.askyesno("Confirm", "Are you sure you want to completely remove this user's access?"):
            conn = database.get_connection()
            cursor = conn.cursor()
            cursor.execute("DELETE FROM Users WHERE user_id=?", (user_id,))
            conn.commit()
            conn.close()
            
            messagebox.showinfo("Success", "User deleted!")
            self.clear_form()
            self.load_users()

    def on_tree_select(self, event):
        selected = self.tree.selection()
        if selected:
            item = self.tree.item(selected[0])
            values = item['values']
            
            self.clear_form()
            self.user_id_var.set(values[0])
            self.username_entry.insert(0, values[1])
            self.role_var.set(values[2])
            
    def clear_form(self):
        self.user_id_var.set("")
        self.username_entry.delete(0, "end")
        self.password_entry.delete(0, "end")
        self.role_var.set("Cashier")

