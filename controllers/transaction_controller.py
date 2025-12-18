from models.invoice_model import create_invoice
from models.transaction_model import add_transaction
from models.db import get_connection
from utils.transaction_constants import (
    VALID_TRANSACTION_TYPES,
    normalize_transaction_type
)

def process_invoice(invoice_number, invoice_type, staff_id, invoice_date, items):


    if not invoice_number or not invoice_number.strip():
        return False, "Invoice number is required"
    if not invoice_type:
        return False, "Invoice type is required"

    # Normalize and validate invoice type (same as transaction types)
    normalized_type = normalize_transaction_type(invoice_type)
    if not normalized_type:
        return False, f"Invalid invoice type: {invoice_type}. Must be one of: {', '.join(VALID_TRANSACTION_TYPES)}"
    
    invoice_type = normalized_type
    if not staff_id or staff_id <= 0:
        return False, "Invalid staff_id: must be a positive integer"
    if not invoice_date:
        return False, "Invoice date is required"
    if not items or not isinstance(items, list) or len(items) == 0:
        return False, "Items list is required and must not be empty"


    for item in items:
        if not isinstance(item, dict):
            return False, "Each item must be a dictionary"
        item_id = item.get("item_id")
        quantity = item.get("quantity")
        if not item_id or item_id <= 0:
            return False, "Invalid item_id in items list"
        if not quantity or quantity <= 0:
            return False, "Invalid quantity in items list"

    conn = None
    cursor = None
    try:

        success, result = create_invoice(invoice_number, invoice_type, staff_id, invoice_date)
        if not success:
            return False, result

        invoice_id = result
        if not invoice_id or invoice_id <= 0:
            return False, "Failed to create invoice: invalid invoice_id returned"


        success, conn_result = get_connection()
        if not success:
            return False, conn_result

        conn = conn_result
        cursor = conn.cursor()


        for item in items:
            item_id = item["item_id"]
            quantity = item["quantity"]
            remarks = item.get("remarks", "")

            transaction_type = invoice_type


            success, result = add_transaction(
                invoice_id,
                item_id,
                staff_id,
                transaction_type,
                quantity,
                remarks
            )
            if not success:

                try:
                    if conn:
                        conn.rollback()
                except:
                    pass
                return False, f"Failed to add transaction for item {item_id}: {result}"


            if transaction_type in ["STOCK_IN", "RETURN"]:
                try:
                    cursor.execute(
                        "UPDATE item SET quantity = quantity + %s WHERE item_id = %s",
                        (quantity, item_id)
                    )
                except Exception as e:
                    try:
                        if conn:
                            conn.rollback()
                    except:
                        pass
                    return False, f"Failed to update item quantity for item {item_id}: {str(e)}"
            else:

                try:
                    cursor.execute(
                        "SELECT quantity FROM item WHERE item_id = %s",
                        (item_id,)
                    )
                    result = cursor.fetchone()
                    if not result:
                        try:
                            if conn:
                                conn.rollback()
                        except:
                            pass
                        return False, f"Item {item_id} not found"

                    available_quantity = result[0] if result else 0
                    if available_quantity < quantity:
                        try:
                            if conn:
                                conn.rollback()
                        except:
                            pass
                        return False, f"Insufficient stock for item {item_id}. Available: {available_quantity}, Requested: {quantity}"

                    cursor.execute(
                        "UPDATE item SET quantity = quantity - %s WHERE item_id = %s",
                        (quantity, item_id)
                    )
                except Exception as e:
                    try:
                        if conn:
                            conn.rollback()
                    except:
                        pass
                    return False, f"Failed to update item quantity for item {item_id}: {str(e)}"


        try:
            conn.commit()
            return True, invoice_id
        except Exception as e:
            try:
                if conn:
                    conn.rollback()
            except:
                pass
            return False, f"Failed to commit invoice: {str(e)}"
    except Exception as e:
        try:
            if conn:
                conn.rollback()
        except:
            pass
        error_msg = f"Failed to process invoice: {str(e)}"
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
