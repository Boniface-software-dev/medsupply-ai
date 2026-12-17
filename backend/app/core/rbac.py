"""Role-based access control. Permissions are checked server-side on every request.

The role is always read from the database, never trusted from the JWT.
"""

ROLE_PERMISSIONS: dict[str, frozenset[str]] = {
    "admin": frozenset({"inventory:read", "inventory:write", "audit:read"}),
    "warehouse_manager": frozenset({"inventory:read", "inventory:write"}),
    "procurement_officer": frozenset({"inventory:read"}),
    "viewer": frozenset({"inventory:read"}),
}

ROLES: tuple[str, ...] = tuple(ROLE_PERMISSIONS)


def has_permission(role: str, permission: str) -> bool:
    return permission in ROLE_PERMISSIONS.get(role, frozenset())
