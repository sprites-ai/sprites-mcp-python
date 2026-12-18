# Sprites MCP for Python: LangChain and LlamaIndex

Python packages for the **Sprites Ads MCP server**. [Sprites](https://www.sprites.ai) is the AI ads agent: it makes
your ads (video included) and runs them on Google, Meta, Microsoft, LinkedIn, TikTok and Reddit, and every change
waits for your approval. Over 10,000 users and 1000+ marketing teams run their ads with Sprites.

![License: MIT](https://img.shields.io/badge/license-MIT-blue) ![MCP: remote](https://img.shields.io/badge/MCP-remote-6E56CF) ![Transport: streamable HTTP](https://img.shields.io/badge/transport-streamable%20HTTP-informational) ![Auth: OAuth](https://img.shields.io/badge/auth-OAuth-success)

**Server URL:** `https://mcp.sprites.ai/mcp` · Streamable HTTP · OAuth 2.1 sign-in (PKCE, dynamic client registration) · no API key

| Package | Install | For |
|---|---|---|
| [`sprites-mcp`](packages/sprites-mcp) | `pip install sprites-mcp` | Base client: browser sign-in, token cache in `~/.sprites/`, MCP session, `sprites-mcp` CLI |
| [`langchain-sprites`](packages/langchain-sprites) | `pip install langchain-sprites` | Sprites tools for LangChain and LangGraph agents |
| [`llama-index-tools-sprites-ai`](packages/llama-index-tools-sprites-ai) | `pip install llama-index-tools-sprites-ai` | `SpritesToolSpec` for LlamaIndex agents |

## Quick start

```python
# LangChain / LangGraph
from langchain_sprites import get_sprites_tools
tools = await get_sprites_tools(["analyze", "optimize", "research", "launch"])

# LlamaIndex
from llama_index.tools.sprites_ai import SpritesToolSpec
tools = await SpritesToolSpec(allowed_tools=["analyze", "optimize"]).to_tool_list_async()

# Plain MCP
from sprites_mcp import connect
async with connect() as session:
    print(await session.call_tool("account_status", {}))
```

The first tool call opens your browser to sign in to Sprites. After that the token is cached and refreshed
automatically.

## What an agent can do with Sprites

- **Analyze** spend and results across Google, Meta, Microsoft, LinkedIn, TikTok and Reddit in one question
- **Optimize**: audits, wasted spend, scaling winners, budget moves, proposed as approval cards
- **Launch** campaigns, ad sets, audiences and A/B tests
- **Create** ad copy and image and video ads
- **Research** competitors, keywords and who AI answers cite
- **SEO and AEO**: posts and pages published to your CMS once you approve them
- **Schedule** recurring reports, checks and autopilots

The same server works in Claude, ChatGPT, Cursor, Codex and Gemini: see
[sprites-ai/ads-mcp-servers](https://github.com/sprites-ai/ads-mcp-servers) and [sprites.ai/mcp](https://www.sprites.ai/mcp).

## Development

```bash
uv venv && uv pip install -e packages/sprites-mcp -e packages/langchain-sprites -e packages/llama-index-tools-sprites-ai pytest pytest-asyncio
for p in packages/*; do (cd $p && python -m pytest -q); done
```

LangChain's MCP adapters pin `mcp<2` and LlamaIndex's newest MCP tools need `mcp>=2`; `sprites-mcp` runs on both,
and CI tests each combination. Releases publish to PyPI from `.github/workflows/publish.yml` with Trusted Publishing.

Plans start at $29/month with a 7-day trial for $1: [sprites.ai/pricing](https://www.sprites.ai/pricing). MIT licensed.
