"""
Centralized transaction type constants and validation utilities.
This is the single source of truth for valid transaction types.
"""

# Valid transaction types (aligned with database ENUM)
VALID_TRANSACTION_TYPES = [
    "STOCK_IN",
    "STOCK_OUT",
    "DAMAGED",
    "EXPIRED",
    "RETURN"
]

# Transaction types that increase stock (add to inventory)
STOCK_INCREASING_TYPES = ["STOCK_IN", "RETURN"]

# Transaction types that decrease stock (remove from inventory)
STOCK_DECREASING_TYPES = ["STOCK_OUT", "DAMAGED", "EXPIRED"]

def is_valid_transaction_type(transaction_type):
    """Check if a transaction type is valid"""
    if not transaction_type:
        return False
    return transaction_type.strip().upper() in VALID_TRANSACTION_TYPES

def normalize_transaction_type(transaction_type):
    """Normalize transaction type to uppercase and trimmed"""
    if not transaction_type:
        return None
    normalized = transaction_type.strip().upper()
    return normalized if normalized in VALID_TRANSACTION_TYPES else None

def increases_stock(transaction_type):
    """Check if transaction type increases stock"""
    normalized = normalize_transaction_type(transaction_type)
    return normalized in STOCK_INCREASING_TYPES

def decreases_stock(transaction_type):
    """Check if transaction type decreases stock"""
    normalized = normalize_transaction_type(transaction_type)
    return normalized in STOCK_DECREASING_TYPES

