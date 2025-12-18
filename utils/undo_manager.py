_last_deleted_transaction = None


def store_deleted_transaction(transaction_data):
    global _last_deleted_transaction
    _last_deleted_transaction = transaction_data


def get_last_deleted_transaction():
    return _last_deleted_transaction


def clear_last_deleted_transaction():
    global _last_deleted_transaction
    _last_deleted_transaction = None

