import sqlite3
import os
import hashlib

DB_FILE = "pos_system.db"

def get_connection():
    """Establish and return a connection to the SQLite database."""
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initialize the database schema for the POS system."""
    conn = get_connection()
    cursor = conn.cursor()
    
    # 1. Create Users Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS Users (
            user_id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL CHECK(role IN ('Admin', 'Manager', 'Cashier'))
        )
    ''')
    
    # 2. Create Products Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS Products (
            product_id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_name TEXT NOT NULL,
            category TEXT,
            price REAL NOT NULL,
            quantity INTEGER NOT NULL DEFAULT 0,
            barcode TEXT UNIQUE
        )
    ''')
    
    # 3. Create Customers Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS Customers (
            customer_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            phone_number TEXT,
            email TEXT,
            address TEXT,
            loyalty_points INTEGER DEFAULT 0
        )
    ''')
    
    # 4. Create Sales Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS Sales (
            sale_id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            user_id INTEGER,
            customer_id INTEGER,
            total_amount REAL NOT NULL,
            payment_method TEXT,
            FOREIGN KEY(user_id) REFERENCES Users(user_id),
            FOREIGN KEY(customer_id) REFERENCES Customers(customer_id)
        )
    ''')
    
    # 5. Create Sales_Items Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS Sales_Items (
            sale_item_id INTEGER PRIMARY KEY AUTOINCREMENT,
            sale_id INTEGER,
            product_id INTEGER,
            quantity INTEGER NOT NULL,
            price REAL NOT NULL,
            FOREIGN KEY(sale_id) REFERENCES Sales(sale_id),
            FOREIGN KEY(product_id) REFERENCES Products(product_id)
        )
    ''')
    
    # 6. Create Inventory Table (for logging stock movements)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS Inventory (
            inventory_id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER,
            change_amount INTEGER NOT NULL,
            reason TEXT,
            date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(product_id) REFERENCES Products(product_id)
        )
    ''')

    # 7. Create Payments Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS Payments (
            payment_id INTEGER PRIMARY KEY AUTOINCREMENT,
            sale_id INTEGER,
            amount REAL NOT NULL,
            payment_method TEXT NOT NULL,
            status TEXT DEFAULT 'Completed',
            date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(sale_id) REFERENCES Sales(sale_id)
        )
    ''')
    
    # Insert default admin user if no users exist
    cursor.execute("SELECT COUNT(*) FROM Users")
    if cursor.fetchone()[0] == 0:
        # Default password is 'admin123'
        pw_hash = hashlib.sha256(b'admin123').hexdigest()
        cursor.execute('''
            INSERT INTO Users (username, password_hash, role)
            VALUES (?, ?, ?)
        ''', ('admin', pw_hash, 'Admin'))
        print("Default admin user created. Username: 'admin', Password: 'admin123'")

    conn.commit()
    conn.close()
    print("Database initialized successfully.")

if __name__ == "__main__":
    init_db()
