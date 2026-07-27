import sqlite3
import os

print("Database")

db_path = "mock_enterprise_erp.db"

def init_db():
    """Initializes the SQLite database and creates necessary tables."""
    if os.path.exists(db_path):
        os.remove(db_path)  # Remove existing database for a fresh start

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Create inventory table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS inventory (
            sku TEXT PRIMARY KEY,
            product_name TEXT NOT NULL,
            stock_quantity INTEGER NOT NULL,
            reorder_point INTEGER NOT NULL,
            unit_price REAL NOT NULL,
            warehouse_location TEXT NOT NULL

        )
    ''')
    
    # Create orders table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS orders (
            order_id TEXT PRIMARY KEY,
            sku TEXT NOT NULL,
            quantity INTEGER NOT NULL,
            total_cost REAL NOT NULL,
            status TEXT NOT NULL,
            FOREIGN KEY (sku) REFERENCES inventory (sku)
        )
    ''')

    # Create CRM Table: Customers
    cursor.execute('''
    CREATE TABLE customers (
        customer_id TEXT PRIMARY KEY,
        company_name TEXT NOT NULL,
        contact_email TEXT NOT NULL,
        account_status TEXT NOT NULL
    )
    ''')

    # Seed Data: Dallas Warehouse Inventory
    inventory_data = [
        ("SKU-1001", "Industrial HVAC Filter - Standard", 15, 50, 45.00, "DFW-Sector-A"),
        ("SKU-1002", "Copper Wire Roll - 500ft", 120, 30, 210.50, "DFW-Sector-B"),
        ("SKU-1003", "Steel Conduit Pipe - 10ft", 8, 100, 15.75, "DFW-Sector-C") # Low stock
    ]

    # Seed Data: Local CRM Accounts
    customer_data = [
        ("CUST-TX-01", "Lone Star Infrastructure", "procurement@lonestarinfra.com", "ACTIVE"),
        ("CUST-TX-02", "Metroplex Builders LLC", "billing@metroplexbuilders.com", "FLAGGED")
    ]

    # Insert inventory data
    cursor.executemany('''
        INSERT OR REPLACE INTO inventory (sku, product_name, stock_quantity, reorder_point, unit_price, warehouse_location)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', inventory_data)

    # Insert customer data
    cursor.executemany('''
        INSERT OR REPLACE INTO customers (customer_id, company_name, contact_email, account_status)
        VALUES (?, ?, ?, ?)
    ''', customer_data)

    conn.commit()
    conn.close()
    print("Database initialized and seeded successfully.")

if __name__ == "__main__":
    init_db()