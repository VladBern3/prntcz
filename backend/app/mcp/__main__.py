"""Local stdio MCP server: `uv run python -m app.mcp` (MCP_USER_EMAIL=<registered user>).

stdout is the protocol channel: logs go to stderr only.
"""

import logging
import sys

from app.core.config import get_settings
from app.mcp.server import IdentityError, build_server, principal_for


def main() -> int:
    logging.basicConfig(stream=sys.stderr, level=logging.INFO, format="%(levelname)s %(message)s")
    try:
        principal = principal_for(get_settings().mcp_user_email)
    except IdentityError as e:
        print(f"prnt-mcp: {e}", file=sys.stderr)
        return 2
    build_server(principal).run(transport="stdio", show_banner=False)
    return 0


if __name__ == "__main__":
    sys.exit(main())
