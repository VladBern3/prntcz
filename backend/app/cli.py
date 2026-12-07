"""Operator CLI. Admin accounts are created only here — never via the API or the assistant.

uv run python -m app.cli seed
uv run python -m app.cli create-admin admin@example.com
"""

import argparse
import getpass
import sys
import uuid

from sqlalchemy import select

from app.core.authz import Principal
from app.core.security import hash_password
from app.db import _session_factory
from app.models import Role, User
from app.seed import seed_catalog
from app.services import retention


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="app.cli")
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("seed", help="create the synthetic catalog (idempotent)")
    admin = sub.add_parser("create-admin", help="create or promote an admin user")
    admin.add_argument("email")
    erase = sub.add_parser("erase-user", help="delete a customer account and all its data")
    erase.add_argument("email")
    cleanup = sub.add_parser("cleanup", help="delete data past its retention period")
    cleanup.add_argument("--dry-run", action="store_true", help="only count what would go")
    args = parser.parse_args(argv)

    with _session_factory()() as db:
        if args.cmd == "seed":
            created = seed_catalog(db)
            db.commit()
            print("catalog seeded" if created else "catalog already present")
        elif args.cmd == "erase-user":
            user = db.scalar(select(User).where(User.email == args.email.strip().lower()))
            if user is None or user.role is Role.ADMIN:
                print("no such customer (admins: demote first)", file=sys.stderr)
                return 1
            # session_id is unused for a user: all of the user's sessions are removed.
            who = Principal(session_id=uuid.UUID(int=0), user_id=user.id, role=user.role)
            print(f"deleted: {dict(retention.erase(db, who))}")
        elif args.cmd == "cleanup":
            counts = retention.purge(db, dry_run=args.dry_run)
            prefix = "[dry run] would delete" if args.dry_run else "deleted"
            print(f"{prefix}: {dict(counts) or 'nothing'}")
        elif args.cmd == "create-admin":
            email = args.email.strip().lower()
            user = db.scalar(select(User).where(User.email == email))
            if user is None:
                password = getpass.getpass("Password (min 12 chars): ")
                if len(password) < 12:
                    print("password too short", file=sys.stderr)
                    return 1
                user = User(email=email, password_hash=hash_password(password))
                db.add(user)
            user.role = Role.ADMIN
            db.commit()
            print(f"{email} is now admin")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
