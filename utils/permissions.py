UNDO_ALLOWED_ROLES = {"admin"}
DELETE_ALLOWED_ROLES = {"admin"}
AUDIT_VIEW_ROLES = {"admin"}


def _get_role(user):
    if not user:
        return None
    if isinstance(user, dict):
        return user.get("role")
    return getattr(user, "role", None)


def can_undo_transaction(user):
    role = _get_role(user)
    if not role:
        return False
    return role.lower() in UNDO_ALLOWED_ROLES


def can_delete_transaction(user):
    role = _get_role(user)
    if not role:
        return False
    return role.lower() in DELETE_ALLOWED_ROLES


def can_view_audit(user):
    role = _get_role(user)
    if not role:
        return False
    return role.lower() in AUDIT_VIEW_ROLES

