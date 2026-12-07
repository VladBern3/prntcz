"""Import every model so Base.metadata is complete (Alembic autogenerate, tests)."""

from app.models.catalog import PrintArea, Product, Variant
from app.models.chat import ChatMessage, Conversation
from app.models.content import Asset, Design, DesignRevision, Feedback
from app.models.identity import AuditEvent, AuthSession, Role, User
from app.models.pricing import DiscountTier, Quote

__all__ = [
    "Asset",
    "AuditEvent",
    "AuthSession",
    "ChatMessage",
    "Conversation",
    "Design",
    "DiscountTier",
    "DesignRevision",
    "Feedback",
    "PrintArea",
    "Product",
    "Quote",
    "Role",
    "User",
    "Variant",
]
