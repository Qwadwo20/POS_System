import customtkinter as ctk
import os
from ui_login import LoginWindow

# Ensure database is initialized before starting
import database
if not os.path.exists("pos_system.db"):
    database.init_db()

if __name__ == "__main__":
    ctk.set_appearance_mode("Dark")
    ctk.set_default_color_theme("blue")
    
    app = LoginWindow()
    app.mainloop()
