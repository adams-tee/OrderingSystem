# app/api.py
from fastapi import FastAPI, HTTPException
import sqlite3
from app.schemas import InventoryItem, CustomerAccount, OrderRequest

app = FastAPI(
    title="Mock Enterprise Systems API",
    description="REST API exposing ERP and CRM data for AI Agent integration.",
    version="1.0.0"
)

DB_PATH = "mock_enterprise_erp.db"

def get_db_connection():
    """Helper function to connect to the database and return dictionary-like rows."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row 
    return conn

# --- ERP Endpoints ---

@app.get("/api/inventory/{sku}", response_model=InventoryItem)
def get_inventory(sku: str):
    """Check stock levels and details for a specific SKU."""
    conn = get_db_connection()
    item = conn.execute("SELECT * FROM inventory WHERE sku = ?", (sku,)).fetchone()
    conn.close()
    
    if not item:
        raise HTTPException(status_code=404, detail=f"SKU {sku} not found in inventory.")
    
    return dict(item)

@app.post("/api/orders", status_code=201)
def create_purchase_order(order: OrderRequest):
    """Create a new purchase order. Validates against schemas.py automatically."""
    conn = get_db_connection()
    item = conn.execute("SELECT * FROM inventory WHERE sku = ?", (order.sku,)).fetchone()
    conn.close()
    
    # Check if the item actually exists before allowing an order
    if not item:
        raise HTTPException(status_code=404, detail=f"Cannot process order. SKU {order.sku} does not exist.")
    
    # In a real scenario, we would INSERT INTO an orders table here.
    # For this mock, we simply return a successful confirmation.
    import random
    order_id = f"PO-{random.randint(1000, 9999)}"
    
    return {
        "status": "success",
        "order_id": order_id,
        "message": f"Successfully placed order for {order.quantity} units of {order.sku}.",
        "requested_by": order.requesting_customer_id or "INTERNAL_SYSTEM"
    }

# --- CRM Endpoints ---

@app.get("/api/customers/{customer_id}", response_model=CustomerAccount)
def get_customer(customer_id: str):
    """Pull account details and status for a specific customer."""
    conn = get_db_connection()
    customer = conn.execute("SELECT * FROM customers WHERE customer_id = ?", (customer_id,)).fetchone()
    conn.close()
    
    if not customer:
        raise HTTPException(status_code=404, detail=f"Customer ID {customer_id} not found.")
    
    return dict(customer)