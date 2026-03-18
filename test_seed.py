import database
import random
from datetime import date

def seed_database():
    conn = database.get_connection()
    cursor = conn.cursor()
    
    print("Seeding test data...")
    
    # 1. Add some Products (Grocery Store items)
    products = [
        ("Fresh Milk 1L", "Dairy", 25.50, 50, "111111"),
        ("Loaf of Bread", "Bakery", 15.00, 30, "222222"),
        ("Sachet Water (Bag)", "Beverages", 5.00, 100, "333333"),
        ("Ghana Jollof Pack", "Meals", 45.00, 15, "444444"),
        ("Plantain Chips", "Snacks", 10.00, 200, "555555"),
        ("Blue Band Margarine", "Pantry", 35.00, 40, "666666"),
        ("Titus Sardines", "Canned", 12.50, 80, "777777"),
        ("Milo Powder 400g", "Beverages", 55.00, 25, "888888"), 
        ("Ideal Milk Evaporated", "Dairy", 8.00, 120, "999999"),
        ("Geisha Mackerel", "Canned", 18.00, 6, "101010") # 6 in stock to intentionally trigger the Low Stock Alert!
    ]
    
    cursor.execute("SELECT COUNT(*) FROM Products")
    if cursor.fetchone()[0] == 0:
        for p in products:
            cursor.execute('''
                INSERT INTO Products (product_name, category, price, quantity, barcode)
                VALUES (?, ?, ?, ?, ?)
            ''', p)
        print("Inserted 10 realistic test products.")
    else:
        print("Products already exist, skipping product seed.")

    # 2. Add some Customers
    customers = [
        ("Kwame Mensah", "0241234567", "kwame@email.com", "Accra", 150),
        ("Akua Osei", "0509876543", "akua@email.com", "Kumasi", 45),
        ("Kofi Annan", "0201112223", "kofi@email.com", "Tema", 300)
    ]
    
    cursor.execute("SELECT COUNT(*) FROM Customers")
    if cursor.fetchone()[0] == 0:
        for c in customers:
            cursor.execute('''
                INSERT INTO Customers (name, phone_number, email, address, loyalty_points)
                VALUES (?, ?, ?, ?, ?)
            ''', c)
        print("Inserted 3 test customers.")
    else:
        print("Customers already exist, skipping customer seed.")

    # 3. Add a couple of dummy sales for Reports to look interesting
    cursor.execute("SELECT COUNT(*) FROM Sales")
    if cursor.fetchone()[0] == 0:
        # Dummy sale 1
        cursor.execute("INSERT INTO Sales (user_id, customer_id, total_amount, payment_method) VALUES (1, 1, 66.00, 'Cash')")
        s1 = cursor.lastrowid
        cursor.execute("INSERT INTO Sales_Items (sale_id, product_id, quantity, price) VALUES (?, 1, 2, 25.50)", (s1,))
        cursor.execute("INSERT INTO Sales_Items (sale_id, product_id, quantity, price) VALUES (?, 2, 1, 15.00)", (s1,))
        cursor.execute("INSERT INTO Payments (sale_id, amount, payment_method) VALUES (?, 66.00, 'Cash')", (s1,))
        cursor.execute("INSERT INTO Inventory (product_id, change_amount, reason) VALUES (1, -2, 'Sale Invoice #1')")
        cursor.execute("INSERT INTO Inventory (product_id, change_amount, reason) VALUES (2, -1, 'Sale Invoice #1')")

        # Dummy sale 2 (Mobile Money)
        cursor.execute("INSERT INTO Sales (user_id, customer_id, total_amount, payment_method) VALUES (1, 2, 45.00, 'Mobile Money')")
        s2 = cursor.lastrowid
        cursor.execute("INSERT INTO Sales_Items (sale_id, product_id, quantity, price) VALUES (?, 4, 1, 45.00)", (s2,))
        cursor.execute("INSERT INTO Payments (sale_id, amount, payment_method) VALUES (?, 45.00, 'Mobile Money')", (s2,))
        cursor.execute("INSERT INTO Inventory (product_id, change_amount, reason) VALUES (4, -1, 'Sale Invoice #2')")

        print("Inserted 2 historic sales for the Analytics Dashboard.")
    else:
        print("Sales already exist, skipping sales seed.")

    conn.commit()
    conn.close()
    print("Database seeding completed! You can now test the modules.")

if __name__ == "__main__":
    seed_database()
