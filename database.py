import sqlite3

DB_NAME = "cafe.db"

def initialize_db():
    """Initialize the database and create tables if they don't exist."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    # Create tables
    cursor.execute('''CREATE TABLE IF NOT EXISTS users (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        username TEXT UNIQUE,
                        password TEXT)''')

    cursor.execute('''CREATE TABLE IF NOT EXISTS menu (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        item TEXT UNIQUE,
                        price INTEGER)''')

    cursor.execute('''CREATE TABLE IF NOT EXISTS orders (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    customer_name TEXT,
                    table_number TEXT,
                    order_details TEXT,
                    total_amount INTEGER,
                    order_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')
    
    # cursor.execute('''CREATE TABLE IF NOT EXISTS orders (
    #                     id INTEGER PRIMARY KEY AUTOINCREMENT,
    #                     customer_name TEXT,
    #                     table_number TEXT,
    #                     items TEXT,
    #                     total INTEGER,
    #                     timestamp DATETIME DEFAULT CURRENT_TIMESTAMP)''')

    # Insert default admin user
    cursor.execute("INSERT OR IGNORE INTO users (username, password) VALUES (?, ?)", ("admin", "password123"))
    
    conn.commit()
    conn.close()

def get_user(username, password):
    """Check if the user exists in the database."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password))
    user = cursor.fetchone()
    conn.close()
    return user

def get_menu():
    """Retrieve the menu items from the database."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT item, price FROM menu")
    menu_items = cursor.fetchall()
    conn.close()
    return menu_items

def add_menu_item(item, price):
    """Add a new menu item to the database."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("INSERT OR IGNORE INTO menu (item, price) VALUES (?, ?)", (item, price))
    conn.commit()
    conn.close()

def remove_menu_item(item):
    """Remove a menu item from the database."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM menu WHERE item=?", (item,))
    conn.commit()
    conn.close()

def save_order(customer_name, table_number, items, total):
    """Save an order to the database."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("INSERT INTO orders (customer_name, table_number, order_details, total_amount) VALUES (?, ?, ?, ?)",
                   (customer_name, table_number, items, total))
    conn.commit()
    conn.close()

def get_customer_history(customer_name):
    conn = sqlite3.connect("cafe.db")
    cursor = conn.cursor()
    cursor.execute("SELECT order_date, table_number, order_details, total_amount FROM orders WHERE customer_name = ?", (customer_name,))
    history = cursor.fetchall()
    conn.close()
    return history
