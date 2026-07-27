# app/mcp_server.py
import requests
import logging
from mcp.server.fastmcp import FastMCP

# 1. Setup Structured Logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("EnterpriseMCP")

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
def create_purchase_order(sku: str, quantity: int) -> dict | str:
    """Triggers a purchase order request in the enterprise ERP system."""
    
    logger.info(f"Action Intent: create_purchase_order | SKU: {sku} | QTY: {quantity}")

    # 2. SECURITY GUARDRAIL
    # A hard limit requiring manual override for large orders
    HUMAN_APPROVED = False 

    if quantity > 100:
        logger.warning(f"GUARDRAIL ALERT: Order quantity {quantity} exceeds auto-approval threshold of 100.")
        
        if not HUMAN_APPROVED:
            logger.error("Execution Blocked: Order requires human approval flag to be True.")
            # We return this string back to the LLM so it knows why it failed!
            return f"ACTION BLOCKED: Cannot order {quantity} units. Orders over 100 require human approval."
        
        logger.info("Human approval flag is True. Proceeding with large order...")

    # If it passes the guardrail (or is <= 100), execute the real API call
    try:
        response = requests.post(f"{API_BASE_URL}/orders", json={"sku": sku, "quantity": quantity})
        response.raise_for_status()
        logger.info(f"Successfully placed order for {sku}.")
        return response.json()
    except requests.exceptions.RequestException as e:
        logger.error(f"API Connection Error: {e}")
        return f"Error connecting to backend: {e}"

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