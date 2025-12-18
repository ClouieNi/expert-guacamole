from models.item_model import (
    create_item,
    get_all_items,
    update_item,
    delete_item
)

def add_item(name, category_id, supplier_id, quantity, min_stock, is_returnable):


    if not category_id or category_id <= 0:
        return False, "Invalid category_id: must be a positive integer"
    if not supplier_id or supplier_id <= 0:
        return False, "Invalid supplier_id: must be a positive integer"


    return create_item(name, category_id, supplier_id, quantity, min_stock, is_returnable)

def fetch_items():

    return get_all_items()

def edit_item(item_id, name, category_id, supplier_id, quantity, min_stock, is_returnable):


    if not item_id or item_id <= 0:
        return False, "Invalid item_id: must be a positive integer"
    if not category_id or category_id <= 0:
        return False, "Invalid category_id: must be a positive integer"
    if not supplier_id or supplier_id <= 0:
        return False, "Invalid supplier_id: must be a positive integer"


    return update_item(item_id, name, category_id, supplier_id, quantity, min_stock, is_returnable)

def remove_item(item_id):


    if not item_id or item_id <= 0:
        return False, "Invalid item_id: must be a positive integer"


    return delete_item(item_id)
