# app/mcp_server.py
import requests
from mcp.server.fastmcp import FastMCP

# Initialize the FastMCP Server (Name only, or use instructions=...)
mcp = FastMCP("Enterprise-Operations-Gateway")

API_BASE_URL = "http://localhost:8000/api"

@mcp.tool()
def check_inventory(sku: str) -> dict:
    """Queries the enterprise ERP system for current stock levels, unit price, and warehouse location for a specific SKU."""
    try:
        response = requests.get(f"{API_BASE_URL}/inventory/{sku}")
        if response.status_code == 200:
            return response.json()
        elif response.status_code == 404:
            return {"error": f"SKU {sku} not found in inventory system."}
        else:
            return {"error": f"ERP returned status code: {response.status_code}"}
    except Exception as e:
        return {"error": f"Failed to connect to ERP API: {str(e)}"}

@mcp.tool()
def create_purchase_order(sku: str, quantity: int, customer_id: str = None) -> dict:
    """Triggers a purchase order request in the enterprise ERP system for a given SKU and quantity."""
    payload = {
        "sku": sku,
        "quantity": quantity,
        "requesting_customer_id": customer_id
    }
    try:
        response = requests.post(f"{API_BASE_URL}/orders", json=payload)
        if response.status_code == 201:
            return response.json()
        else:
            return {"error": f"Order processing failed: {response.text}"}
    except Exception as e:
        return {"error": f"Failed to connect to ERP API: {str(e)}"}

@mcp.tool()
def check_customer_account(customer_id: str) -> dict:
    """Pulls account status and contact details for a specific customer ID from the enterprise CRM system."""
    try:
        response = requests.get(f"{API_BASE_URL}/customers/{customer_id}")
        if response.status_code == 200:
            return response.json()
        elif response.status_code == 404:
            return {"error": f"Customer ID {customer_id} not found in CRM."}
        else:
            return {"error": f"CRM returned status code: {response.status_code}"}
    except Exception as e:
        return {"error": f"Failed to connect to CRM API: {str(e)}"}

if __name__ == "__main__":
    mcp.run(transport="stdio")