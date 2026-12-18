"""Connect to the hosted Sprites MCP server with OAuth 2.1 (PKCE + dynamic client registration)."""

from __future__ import annotations

import os
from collections.abc import AsyncIterator, Awaitable, Callable
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any

from mcp import ClientSession
from mcp.client.auth import OAuthClientProvider
from mcp.client.streamable_http import streamable_http_client
from mcp.shared._httpx_utils import create_mcp_http_client
from mcp.shared.auth import OAuthClientMetadata

from sprites_mcp import __version__
from sprites_mcp.loopback import DEFAULT_PORT, LoopbackCallback
from sprites_mcp.storage import FileTokenStorage

SPRITES_MCP_URL = "https://mcp.sprites.ai/mcp"
CLIENT_NAME = "Sprites MCP Python client"


def server_url() -> str:
    """`$SPRITES_MCP_URL`, else the hosted server."""
    return os.environ.get("SPRITES_MCP_URL") or SPRITES_MCP_URL


class SpritesOAuth(OAuthClientProvider):
    """`OAuthClientProvider` that also restores the token expiry from the disk cache.

    The SDK computes expiry only when it receives a token, so a token loaded from disk in a
    new process has no expiry and is sent until the server answers 401, which restarts the
    whole browser sign-in. Restoring it lets an expired token be refreshed silently instead.

    It is an `httpx.Auth` on mcp 1.x and an `httpx2.Auth` on mcp 2.x, matching whichever
    HTTP client the installed SDK builds.
    """

    def __init__(
        self,
        storage: FileTokenStorage,
        server_url: str,
        client_metadata: OAuthClientMetadata,
        redirect_handler: Callable[[str], Awaitable[None]],
        callback_handler: Callable[[], Awaitable[Any]],
    ) -> None:
        super().__init__(
            server_url=server_url,
            client_metadata=client_metadata,
            storage=storage,
            redirect_handler=redirect_handler,
            callback_handler=callback_handler,
        )
        self._file_storage = storage

    async def _initialize(self) -> None:
        await super()._initialize()
        self.context.token_expiry_time = self._file_storage.expires_at


def oauth_provider(
    url: str | None = None,
    *,
    token_dir: Path | None = None,
    port: int | None = None,
    open_browser: bool = True,
    client_name: str = CLIENT_NAME,
) -> SpritesOAuth:
    """Build the HTTP auth that signs requests to the Sprites MCP server.

    The first tool call on a machine opens the browser to sign in to Sprites; the
    registered client and tokens are then cached in `~/.sprites/` (or `token_dir`) and
    refreshed automatically.
    """
    url = url or server_url()
    callback = LoopbackCallback(
        port=port or int(os.environ.get("SPRITES_OAUTH_PORT", DEFAULT_PORT)),
        open_browser=open_browser,
    )
    return SpritesOAuth(
        storage=FileTokenStorage(url, token_dir),
        server_url=url,
        client_metadata=OAuthClientMetadata(
            client_name=client_name,
            client_uri="https://www.sprites.ai/mcp",
            software_id="sprites-mcp-python",
            software_version=__version__,
            redirect_uris=[callback.redirect_uri],
            grant_types=["authorization_code", "refresh_token"],
            response_types=["code"],
            token_endpoint_auth_method="none",
        ),
        redirect_handler=callback.redirect_handler,
        callback_handler=callback.callback_handler,
    )


@asynccontextmanager
async def connect(
    url: str | None = None,
    *,
    auth: Any = None,
    token_dir: Path | None = None,
    port: int | None = None,
    open_browser: bool = True,
) -> AsyncIterator[ClientSession]:
    """Open an initialized MCP session to Sprites.

    ```python
    async with connect() as session:
        tools = await session.list_tools()
    ```
    """
    url = url or server_url()
    auth = auth or oauth_provider(url, token_dir=token_dir, port=port, open_browser=open_browser)
    async with (
        create_mcp_http_client(auth=auth) as client,
        streamable_http_client(url, http_client=client) as streams,
        # mcp 1.x yields (read, write, get_session_id); 2.x yields (read, write).
        ClientSession(streams[0], streams[1]) as session,
    ):
        await session.initialize()
        yield session


def logout(url: str | None = None, *, token_dir: Path | None = None) -> bool:
    """Forget the cached Sprites sign-in for this server. Returns whether one existed."""
    return FileTokenStorage(url or server_url(), token_dir).clear()
