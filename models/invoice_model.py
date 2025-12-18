from models.db import get_connection
import random
import string
from utils.transaction_constants import (
    VALID_TRANSACTION_TYPES,
    normalize_transaction_type
)

def invoice_exists(invoice_number):
    """Check if an invoice number already exists in the database"""
    conn = None
    cursor = None
    try:
        success, result = get_connection()
        if not success:
            return False  # Assume doesn't exist if we can't check
        
        conn = result
        cursor = conn.cursor()
        cursor.execute(
            "SELECT 1 FROM invoice WHERE invoice_number = %s LIMIT 1",
            (invoice_number,)
        )
        return cursor.fetchone() is not None
    except Exception as e:
        print(f"Error checking invoice existence: {e}")
        return False  # Assume doesn't exist on error
    finally:
        try:
            if cursor:
                cursor.close()
        except:
            pass
        try:
            if conn and conn.is_connected():
                conn.close()
        except:
            pass

def generate_unique_invoice_number(base_number):
    """Generate a unique invoice number by appending random suffix if needed"""
    invoice_number = base_number
    attempts = 0
    max_attempts = 5
    
    while attempts < max_attempts:
        if not invoice_exists(invoice_number):
            return invoice_number
        
        # Append random 3-character suffix
        suffix = ''.join(random.choices(string.ascii_uppercase + string.digits, k=3))
        invoice_number = f"{base_number}-{suffix}"
        attempts += 1
    
    # If still not unique after max attempts, append timestamp + random
    import time
    timestamp_suffix = str(int(time.time() * 1000))[-6:]  # Last 6 digits of milliseconds
    random_suffix = ''.join(random.choices(string.ascii_uppercase + string.digits, k=2))
    return f"{base_number}-{timestamp_suffix}{random_suffix}"

def create_invoice(invoice_number, invoice_type, created_by, invoice_date):


    if not invoice_number or not invoice_number.strip():
        return False, "Invoice number is required"
    if not invoice_type:
        return False, "Invoice type is required"

    # Normalize and validate invoice type (same as transaction types)
    normalized_type = normalize_transaction_type(invoice_type)
    if not normalized_type:
        return False, f"Invalid invoice type: {invoice_type}. Must be one of: {', '.join(VALID_TRANSACTION_TYPES)}"
    
    invoice_type = normalized_type
    if not created_by or created_by <= 0:
        return False, "Invalid created_by: must be a positive integer"
    if not invoice_date:
        return False, "Invoice date is required"

    conn = None
    cursor = None
    try:
        success, result = get_connection()
        if not success:
            return False, result

        conn = result
        cursor = conn.cursor()
        
        # Ensure invoice number is unique before inserting
        final_invoice_number = generate_unique_invoice_number(invoice_number.strip())
        
        try:
            cursor.execute(
                "INSERT INTO invoice (invoice_number, invoice_type, created_by, invoice_date) VALUES (%s, %s, %s, %s)",
                (final_invoice_number, invoice_type, created_by, invoice_date)
            )
            conn.commit()
            invoice_id = cursor.lastrowid
            return True, invoice_id
        except Exception as insert_error:
            # Handle race condition: if duplicate key error occurs despite check, generate new number and retry once
            error_str = str(insert_error).lower()
            if ('1062' in error_str or '23000' in error_str or 'duplicate' in error_str) and 'invoice_number' in error_str:
                # Race condition detected - generate a completely new number and retry once
                import time
                timestamp_suffix = str(int(time.time() * 1000))[-8:]  # Last 8 digits of milliseconds
                random_suffix = ''.join(random.choices(string.ascii_uppercase + string.digits, k=4))
                final_invoice_number = f"{invoice_number.strip()}-{timestamp_suffix}{random_suffix}"
                
                try:
                    conn.rollback()
                    cursor.execute(
                        "INSERT INTO invoice (invoice_number, invoice_type, created_by, invoice_date) VALUES (%s, %s, %s, %s)",
                        (final_invoice_number, invoice_type, created_by, invoice_date)
                    )
                    conn.commit()
                    invoice_id = cursor.lastrowid
                    return True, invoice_id
                except Exception as retry_error:
                    # If retry also fails, return error
                    try:
                        if conn:
                            conn.rollback()
                    except:
                        pass
                    error_msg = f"Failed to create invoice after retry: {str(retry_error)}"
                    print(error_msg)
                    return False, error_msg
            else:
                # Not a duplicate key error, re-raise
                raise insert_error
    except Exception as e:
        try:
            if conn:
                conn.rollback()
        except:
            pass
        error_msg = f"Failed to create invoice: {str(e)}"
        print(error_msg)
        return False, error_msg
    finally:
        try:
            if cursor:
                cursor.close()
        except:
            pass
        try:
            if conn and conn.is_connected():
                conn.close()
        except:
            pass

def get_all_invoices():

    conn = None
    cursor = None
    try:
        success, result = get_connection()
        if not success:
            return False, result

        conn = result
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM invoice")
        data = cursor.fetchall()
        return True, data if data else []
    except Exception as e:
        error_msg = f"Failed to get invoices: {str(e)}"
        print(error_msg)
        return False, error_msg
    finally:
        try:
            if cursor:
                cursor.close()
        except:
            pass
        try:
            if conn and conn.is_connected():
                conn.close()
        except:
            pass

def get_invoice_by_id(invoice_id):

    if not invoice_id or invoice_id <= 0:
        return False, "Invalid invoice_id: must be a positive integer"

    conn = None
    cursor = None
    try:
        success, result = get_connection()
        if not success:
            return False, result

        conn = result
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            "SELECT * FROM invoice WHERE invoice_id = %s",
            (invoice_id,)
        )
        data = cursor.fetchone()
        return True, data
    except Exception as e:
        error_msg = f"Failed to get invoice by ID: {str(e)}"
        print(error_msg)
        return False, error_msg
    finally:
        try:
            if cursor:
                cursor.close()
        except:
            pass
        try:
            if conn and conn.is_connected():
                conn.close()
        except:
            pass
