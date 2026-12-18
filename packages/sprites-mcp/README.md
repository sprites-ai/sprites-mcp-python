# sprites-mcp

Python client for the **Sprites Ads MCP server**. [Sprites](https://www.sprites.ai) is the AI ads agent: it makes
your ads (video included) and runs them on Google, Meta, Microsoft, LinkedIn, TikTok and Reddit. Every change
waits for your approval.

This package signs you in to Sprites (OAuth 2.1 with PKCE and dynamic client registration, no API key), caches
the token in `~/.sprites/`, and opens an MCP session to `https://mcp.sprites.ai/mcp` over Streamable HTTP.

```bash
pip install sprites-mcp
sprites-mcp login     # opens the browser once, then the token is cached and refreshed
sprites-mcp tools     # lists the tools
```

```python
import asyncio
from sprites_mcp import connect

async def main():
    async with connect() as session:
        result = await session.call_tool(
            "analyze", {"goal": "How did my Google and Meta ads do last week?", "channel": "all"}
        )
        print(result.content[0].text)

asyncio.run(main())
```

Framework integrations built on it:

- [`langchain-sprites`](https://pypi.org/project/langchain-sprites/): Sprites tools for LangChain and LangGraph agents
- [`llama-index-tools-sprites-ai`](https://pypi.org/project/llama-index-tools-sprites-ai/): `SpritesToolSpec` for LlamaIndex agents

| Setting | Default | |
|---|---|---|
| `SPRITES_MCP_URL` | `https://mcp.sprites.ai/mcp` | MCP endpoint |
| `SPRITES_HOME` | `~/.sprites` | token cache directory (written 0700/0600) |
| `SPRITES_OAUTH_PORT` | `33418` | loopback port for the sign-in redirect |

Use `connect(open_browser=False)` or `sprites-mcp --no-browser login` on a machine without a browser: the sign-in
URL is printed instead. `sprites-mcp logout` deletes the cached sign-in.

Works with `mcp` 1.24+ and 2.x. MIT licensed. Plans start at $29/month with a 7-day trial for $1:
[sprites.ai/pricing](https://www.sprites.ai/pricing).
