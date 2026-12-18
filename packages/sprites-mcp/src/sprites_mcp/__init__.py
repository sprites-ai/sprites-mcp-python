"""Python client for the hosted Sprites MCP server (https://mcp.sprites.ai/mcp).

Sprites is the AI ads agent: it makes your ads and runs them on Google, Meta, Microsoft,
LinkedIn, TikTok and Reddit, and every change waits for your approval.
"""

__version__ = "0.1.0"

from sprites_mcp.client import (  # noqa: E402
    SPRITES_MCP_URL,
    SpritesOAuth,
    connect,
    logout,
    oauth_provider,
    server_url,
)
from sprites_mcp.loopback import LoopbackCallback, OAuthCallbackError  # noqa: E402
from sprites_mcp.storage import FileTokenStorage, default_token_dir  # noqa: E402

__all__ = [
    "SPRITES_MCP_URL",
    "FileTokenStorage",
    "LoopbackCallback",
    "OAuthCallbackError",
    "SpritesOAuth",
    "__version__",
    "connect",
    "default_token_dir",
    "logout",
    "oauth_provider",
    "server_url",
]
