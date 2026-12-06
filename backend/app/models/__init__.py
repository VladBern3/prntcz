"""Import every model so Base.metadata is complete (Alembic autogenerate, tests)."""

from app.models.catalog import PrintArea, Product, Variant
from app.models.content import Asset, Design, DesignRevision, Feedback
from app.models.identity import AuditEvent, AuthSession, Role, User

__all__ = [
    "Asset",
    "AuditEvent",
    "AuthSession",
    "Design",
    "DesignRevision",
    "Feedback",
    "PrintArea",
    "Product",
    "Role",
    "User",
    "Variant",
]
