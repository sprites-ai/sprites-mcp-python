"""`SpritesToolSpec`: the hosted Sprites MCP server as LlamaIndex tools.

Sprites makes your ads (video included) and runs them on Google, Meta, Microsoft, LinkedIn,
TikTok and Reddit. Every change it proposes waits for your approval.
"""

from __future__ import annotations

from pathlib import Path

from llama_index.tools.mcp import BasicMCPClient, McpToolSpec
from sprites_mcp import oauth_provider, server_url

# Sprites tools hand a job to an agent that reads the account before it answers, so a
# call can run for minutes; LlamaIndex's 30-second default would cut most of them off.
DEFAULT_TIMEOUT_SECONDS = 600


class SpritesToolSpec(McpToolSpec):
    """Sprites' MCP tools as LlamaIndex `FunctionTool`s.

    The first call opens the browser to sign in to Sprites (OAuth 2.1 with PKCE); the
    token is cached in `~/.sprites/` and refreshed automatically.

    ```python
    from llama_index.tools.sprites_ai import SpritesToolSpec

    tools = await SpritesToolSpec(allowed_tools=["analyze", "optimize"]).to_tool_list_async()
    ```
    """

    def __init__(
        self,
        allowed_tools: list[str] | None = None,
        *,
        url: str | None = None,
        token_dir: Path | None = None,
        open_browser: bool = True,
        timeout: int = DEFAULT_TIMEOUT_SECONDS,
        client: BasicMCPClient | None = None,
    ) -> None:
        if client is None:
            url = url or server_url()
            client = BasicMCPClient(
                url,
                auth=oauth_provider(url, token_dir=token_dir, open_browser=open_browser),
                timeout=timeout,
                sse_read_timeout=timeout,
            )
        super().__init__(client=client, allowed_tools=allowed_tools)
