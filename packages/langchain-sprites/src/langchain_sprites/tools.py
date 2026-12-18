"""Expose the Sprites MCP server's tools as LangChain tools."""

from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path
from types import TracebackType
from typing import Any

from langchain_core.tools import BaseTool
from langchain_mcp_adapters.sessions import StreamableHttpConnection
from langchain_mcp_adapters.tools import load_mcp_tools
from mcp import ClientSession
from sprites_mcp import connect, oauth_provider, server_url


def sprites_connection(
    url: str | None = None,
    *,
    token_dir: Path | None = None,
    open_browser: bool = True,
) -> StreamableHttpConnection:
    """A `langchain-mcp-adapters` connection to Sprites, signed in with OAuth.

    Use it on its own or as one server of a `MultiServerMCPClient`:

    ```python
    client = MultiServerMCPClient({"sprites": sprites_connection()})
    ```
    """
    url = url or server_url()
    return StreamableHttpConnection(
        transport="streamable_http",
        url=url,
        auth=oauth_provider(url, token_dir=token_dir, open_browser=open_browser),
    )


def _select(tools: list[BaseTool], include: Sequence[str] | None) -> list[BaseTool]:
    if include is None:
        return tools
    wanted = set(include)
    unknown = wanted - {tool.name for tool in tools}
    if unknown:
        raise ValueError(f"Sprites has no tools named: {', '.join(sorted(unknown))}")
    return [tool for tool in tools if tool.name in wanted]


async def get_sprites_tools(
    include: Sequence[str] | None = None,
    *,
    url: str | None = None,
    token_dir: Path | None = None,
    open_browser: bool = True,
) -> list[BaseTool]:
    """Load Sprites' tools. Each call opens its own short MCP session, so the tools can be
    handed to any agent without keeping a connection open.

    `include` keeps only the named tools, e.g. `["analyze", "optimize", "launch"]`.
    """
    connection = sprites_connection(url, token_dir=token_dir, open_browser=open_browser)
    tools = await load_mcp_tools(None, connection=connection, server_name="sprites")
    return _select(tools, include)


class SpritesToolkit:
    """Sprites' tools bound to one open MCP session, for agents that make many calls.

    ```python
    async with SpritesToolkit() as toolkit:
        agent = create_agent(model, toolkit.get_tools())
    ```
    """

    def __init__(
        self,
        include: Sequence[str] | None = None,
        *,
        url: str | None = None,
        token_dir: Path | None = None,
        open_browser: bool = True,
        session: ClientSession | None = None,
    ) -> None:
        self.include = include
        self.url = url
        self.token_dir = token_dir
        self.open_browser = open_browser
        self._session = session
        self._connection: Any = None
        self._tools: list[BaseTool] | None = None

    async def __aenter__(self) -> SpritesToolkit:
        if self._session is None:
            self._connection = connect(
                self.url, token_dir=self.token_dir, open_browser=self.open_browser
            )
            self._session = await self._connection.__aenter__()
        tools = await load_mcp_tools(self._session, server_name="sprites")
        self._tools = _select(tools, self.include)
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        if self._connection is not None:
            await self._connection.__aexit__(exc_type, exc, tb)
            self._connection = None
            self._session = None
        self._tools = None

    def get_tools(self) -> list[BaseTool]:
        if self._tools is None:
            raise RuntimeError("Use SpritesToolkit as `async with SpritesToolkit() as toolkit:`")
        return list(self._tools)
