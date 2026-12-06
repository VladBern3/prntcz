"""Operator CLI. Admin accounts are created only here — never via the API or the assistant.

uv run python -m app.cli seed
uv run python -m app.cli create-admin admin@example.com
"""

import argparse
import getpass
import sys

from sqlalchemy import select

from app.core.security import hash_password
from app.db import _session_factory
from app.models import Role, User
from app.seed import seed_catalog


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="app.cli")
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("seed", help="create the synthetic catalog (idempotent)")
    admin = sub.add_parser("create-admin", help="create or promote an admin user")
    admin.add_argument("email")
    args = parser.parse_args(argv)

    with _session_factory()() as db:
        if args.cmd == "seed":
            created = seed_catalog(db)
            db.commit()
            print("catalog seeded" if created else "catalog already present")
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
