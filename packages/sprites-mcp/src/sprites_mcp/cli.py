"""`sprites-mcp` command: sign in once, list the tools, sign out."""

from __future__ import annotations

import argparse
import asyncio
import sys

from sprites_mcp.client import connect, logout, server_url


async def _tools(url: str, open_browser: bool) -> int:
    async with connect(url, open_browser=open_browser) as session:
        result = await session.list_tools()
    for tool in result.tools:
        first_line = (tool.description or "").strip().splitlines()[0:1]
        print(f"{tool.name}\t{first_line[0] if first_line else ''}")
    return 0


async def _login(url: str, open_browser: bool) -> int:
    async with connect(url, open_browser=open_browser) as session:
        result = await session.list_tools()
    print(f"Connected to {url}: {len(result.tools)} tools available.")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="sprites-mcp", description="Sprites MCP client")
    parser.add_argument("--url", default=None, help="MCP server URL (default: %(default)s)")
    parser.add_argument(
        "--no-browser", action="store_true", help="print the sign-in URL instead of opening it"
    )
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("login", help="sign in to Sprites and cache the token in ~/.sprites")
    sub.add_parser("tools", help="list the tools the server exposes")
    sub.add_parser("logout", help="delete the cached sign-in")
    args = parser.parse_args(argv)
    url = args.url or server_url()
    if args.command == "logout":
        print("Signed out." if logout(url) else "No cached sign-in.")
        return 0
    runner = _login if args.command == "login" else _tools
    try:
        return asyncio.run(runner(url, not args.no_browser))
    except KeyboardInterrupt:
        return 130
    except Exception as exc:  # noqa: BLE001 - a CLI reports the failure and exits non-zero
        print(f"sprites-mcp: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
