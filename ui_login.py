import customtkinter as ctk
import hashlib
from tkinter import messagebox
import database

class LoginWindow(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        self.title("POS System - Login")
        self.geometry("500x480")
        self.resizable(False, False)
        
        # Background setting
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)
        
        # Center Frame (Card)
        self.main_frame = ctk.CTkFrame(self, width=380, height=420, corner_radius=20, fg_color=("gray90", "gray13"))
        self.main_frame.grid(row=0, column=0)
        self.main_frame.grid_propagate(False) 
        
        # UI Elements
        self.title_label = ctk.CTkLabel(self.main_frame, text="🔐 Secure Login", font=ctk.CTkFont(size=26, weight="bold"))
        self.title_label.pack(pady=(40, 10))
        
        self.subtitle_label = ctk.CTkLabel(self.main_frame, text="Welcome back! Please enter your details.", font=ctk.CTkFont(size=14), text_color="gray")
        self.subtitle_label.pack(pady=(0, 30))
        
        self.username_entry = ctk.CTkEntry(self.main_frame, placeholder_text="👤 Username", width=280, height=45, corner_radius=8, font=ctk.CTkFont(size=14))
        self.username_entry.pack(pady=10)
        
        self.password_entry = ctk.CTkEntry(self.main_frame, placeholder_text="🔑 Password", show="*", width=280, height=45, corner_radius=8, font=ctk.CTkFont(size=14))
        self.password_entry.pack(pady=10)
        
        self.login_button = ctk.CTkButton(self.main_frame, text="Login →", command=self.login, width=280, height=45, corner_radius=8, font=ctk.CTkFont(weight="bold", size=15))
        self.login_button.pack(pady=(30, 20))
        
    def login(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get()
        
        if not username or not password:
            messagebox.showerror("Error", "Please enter both username and password")
            return
            
        pw_hash = hashlib.sha256(password.encode()).hexdigest()
        
        conn = database.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM Users WHERE username = ? AND password_hash = ?", (username, pw_hash))
        user = cursor.fetchone()
        conn.close()
        
        if user:
            role = user['role']
            user_data = dict(user)
            self.destroy() # Close login window
            
            # Start dashboard
            from ui_dashboard import DashboardWindow
            dash = DashboardWindow(user_data)
            dash.mainloop()
        else:
            messagebox.showerror("Error", "Invalid username or password")

if __name__ == "__main__":
    app = LoginWindow()
    app.mainloop()
