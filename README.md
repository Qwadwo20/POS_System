# POS System

A modern Point of Sale (POS) application built with Python, [CustomTkinter](https://github.com/TomSchimansky/CustomTkinter) for a sleek, dark-themed GUI, and SQLite for the database.

## Features
- **User Authentication**: Role-based access control (Admin, Manager, Cashier).
- **Inventory Management**: Create, view, update, and delete products. Track stock quantities and changes over time.
- **Customer Management**: Keep track of customer contact information and loyalty points.
- **Sales & Checkout**: Process sales, manage carts, apply discounts, and handle different payment methods.
- **Reporting**: Generate sales and inventory movement reports.
- **Hardware Integration**: Includes native hardware scanner support (via input interfaces).

## Requirements
- Python 3.8+
- `customtkinter` (for the GUI)

## Installation & Setup

1. **Clone the repository** (if you haven't already):
   ```bash
   git clone <your-github-repo-url>
   cd "POS_System"
   ```

2. **Install dependencies**:
   ```bash
   pip install customtkinter
   ```

3. **Run the application**:
   ```bash
   python main.py
   ```

## First Time Run & Default Configuration
When you run the application for the first time, it will automatically initialize the SQLite database (`pos_system.db`) and create a default administrator account.

**Default Login Credentials:**
- **Username:** `admin`
- **Password:** `admin123`
- **Role:** `Admin`

*Note: It is highly recommended to log in and change the default password or create a new admin account immediately after your first login.*

## Project Structure
- `main.py`: Entry point for the application.
- `database.py`: Handles SQLite database initialization, table creation, and seed data.
- `ui_*.py`: Various UI modules (Dashboard, Login, Customers, Inventory, POS, Products, Reports, Users) built with CustomTkinter.
- `pos_system.db`: The SQLite database file (automatically generated).

## Contributing
Feel free to fork the project, create a feature branch, and submit a Pull Request!

## License
MIT License
