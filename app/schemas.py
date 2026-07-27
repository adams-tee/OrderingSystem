# app/schemas.py
from pydantic import BaseModel, Field, EmailStr
from typing import Optional

# --- CRM Contracts ---
class CustomerAccount(BaseModel):
    customer_id: str = Field(..., description="Unique alphanumeric customer ID")
    company_name: str = Field(..., description="Name of the client company")
    contact_email: str = Field(..., description="Primary contact email address")
    account_status: str = Field(..., description="Current standing of the account (e.g., ACTIVE, FLAGGED)")

# --- ERP Contracts ---
class InventoryItem(BaseModel):
    sku: str = Field(..., description="The product SKU ID")
    product_name: str = Field(..., description="Standardized product name")
    stock_quantity: int = Field(..., description="Current physical count in the warehouse")
    reorder_point: int = Field(..., description="Minimum stock level before reorder is required")
    unit_price: float = Field(..., description="Price per unit in USD")
    warehouse_location: str = Field(..., description="Physical zone in the DFW warehouse")

class OrderRequest(BaseModel):
    sku: str = Field(..., description="The SKU of the item to order")
    quantity: int = Field(..., gt=0, description="Number of units to order. Must be greater than 0.")
    requesting_customer_id: Optional[str] = Field(None, description="The customer ID if this order is for a specific client")