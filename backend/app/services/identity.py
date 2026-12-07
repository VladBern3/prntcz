"""Sessions, registration, login and guest-to-account handover."""

import uuid
from datetime import UTC, datetime, timedelta

from sqlalchemy import delete, select, update
from sqlalchemy.orm import Session

from app.core.authz import Principal
from app.core.config import get_settings
from app.core.security import hash_password, hash_token, new_session_token, verify_password
from app.models import Asset, AuthSession, Conversation, Design, Order, Quote, Role, User


class EmailTakenError(Exception):
    pass


class InvalidCredentialsError(Exception):
    pass


def _now() -> datetime:
    return datetime.now(UTC)


def create_session(db: Session, user: User | None = None) -> tuple[AuthSession, str]:
    s = get_settings()
    ttl = s.user_session_ttl_days if user else s.guest_session_ttl_days
    token = new_session_token()
    session = AuthSession(
        token_hash=hash_token(token),
        user_id=user.id if user else None,
        expires_at=_now() + timedelta(days=ttl),
    )
    db.add(session)
    db.flush()
    return session, token


def resolve_session(db: Session, token: str | None) -> Principal | None:
    if not token or len(token) > 128:
        return None
    row = db.execute(
        select(AuthSession, User)
        .outerjoin(User, AuthSession.user_id == User.id)
        .where(AuthSession.token_hash == hash_token(token), AuthSession.expires_at > _now())
    ).first()
    if row is None:
        return None
    session, user = row
    return Principal(
        session_id=session.id,
        user_id=user.id if user else None,
        role=user.role if user else Role.GUEST,
    )


def _hand_over(db: Session, old_session_id: uuid.UUID | None, user: User) -> None:
    """Attach the guest's designs, assets, chats, quotes and orders to the account they just
    signed into."""
    if old_session_id is None:
        return
    for model in (Design, Asset, Conversation, Quote, Order):
        db.execute(
            update(model)
            .where(model.owner_session_id == old_session_id, model.owner_user_id.is_(None))
            .values(owner_user_id=user.id)
        )


def _rotate(db: Session, old: Principal | None, user: User) -> str:
    """New token on every privilege change (prevents session fixation)."""
    _hand_over(db, old.session_id if old else None, user)
    _, token = create_session(db, user)
    if old is not None:
        db.execute(delete(AuthSession).where(AuthSession.id == old.session_id))
    return token


def register(db: Session, email: str, password: str, current: Principal | None) -> str:
    email = email.strip().lower()
    if db.scalar(select(User.id).where(User.email == email)):
        raise EmailTakenError
    user = User(email=email, password_hash=hash_password(password), role=Role.CUSTOMER)
    db.add(user)
    db.flush()
    return _rotate(db, current, user)


def login(db: Session, email: str, password: str, current: Principal | None) -> str:
    user = db.scalar(select(User).where(User.email == email.strip().lower()))
    if not verify_password(password, user.password_hash if user else None) or user is None:
        raise InvalidCredentialsError
    return _rotate(db, current, user)


def logout(db: Session, current: Principal) -> None:
    db.execute(delete(AuthSession).where(AuthSession.id == current.session_id))
