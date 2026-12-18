"""The two `mcp` SDK majors this package supports.

LangChain's MCP adapters still pin `mcp<2` while LlamaIndex's MCP tools moved to `mcp>=2`,
so the base client runs on both. The differences it touches are small: v2 moved the HTTP
stack from httpx to httpx2, returns the OAuth redirect as an `AuthorizationCodeResult`
instead of a `(code, state)` tuple, and its Streamable HTTP transport yields two streams
instead of three.
"""

from __future__ import annotations

from typing import Any

try:
    from mcp.shared.auth import AuthorizationCodeResult
except ImportError:  # mcp 1.x
    AuthorizationCodeResult = None  # type: ignore[assignment,misc]

MCP_V2 = AuthorizationCodeResult is not None


def callback_result(code: str, state: str | None, iss: str | None) -> Any:
    """What the installed SDK expects a callback handler to return."""
    if AuthorizationCodeResult is not None:
        return AuthorizationCodeResult(code=code, state=state, iss=iss)
    return code, state
