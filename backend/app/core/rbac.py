"""Role-based access control."""

ROLE_PERMISSIONS: dict[str, frozenset[str]] = {
    "admin": frozenset({"inventory:read", "inventory:write", "audit:read"}),
    "warehouse_manager": frozenset({"inventory:read", "inventory:write"}),
    "procurement_officer": frozenset({"inventory:read"}),
    "viewer": frozenset({"inventory:read"}),
    "demo": frozenset({"inventory:read", "inventory:write"}),
}

ROLES: tuple[str, ...] = tuple(ROLE_PERMISSIONS)


def has_permission(role: str, permission: str) -> bool:
    return permission in ROLE_PERMISSIONS.get(role, frozenset())