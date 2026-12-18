# langchain-sprites

LangChain integration for [Sprites](https://www.sprites.ai), the AI ads agent. Give a LangChain or LangGraph agent
the Sprites tools and it can analyze, optimize and launch campaigns on Google, Meta, Microsoft, LinkedIn, TikTok and
Reddit, research competitors and keywords, make ad creatives (video included) and write SEO and AEO pages. Every
change Sprites proposes waits for your approval.

```bash
pip install langchain-sprites
```

The first tool call opens your browser to sign in to Sprites (OAuth, no API key). The token is cached in
`~/.sprites/` and refreshed automatically.

## Tools for any agent

```python
from langchain.agents import create_agent
from langchain_sprites import get_sprites_tools

tools = await get_sprites_tools(["analyze", "optimize", "research", "launch"])
agent = create_agent("anthropic:claude-sonnet-4-5", tools)
await agent.ainvoke({"messages": "Find the wasted spend in my Google Ads and propose fixes"})
```

Each tool opens its own short MCP session, so they can be handed around freely. For many calls in a row, keep one
session open:

```python
from langchain_sprites import SpritesToolkit

async with SpritesToolkit() as toolkit:
    agent = create_agent(model, toolkit.get_tools())
```

## With other MCP servers

```python
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain_sprites import sprites_connection

client = MultiServerMCPClient({"sprites": sprites_connection(), "other": {...}})
tools = await client.get_tools()
```

## What the tools do

| Tool | Use it for |
|---|---|
| `analyze` | Performance, spend, results and quick lookups across every connected ad account |
| `optimize` | Audits, wasted spend, scaling winners, budget moves |
| `research` | Competitors' ads, keyword research, who AI answers cite |
| `create_creative` | Ad copy, image and video ad concepts |
| `launch` | New campaigns, ad sets, audiences and A/B tests |
| `change` | One specific edit: budget, pause, targeting, negatives |
| `write_seo_blog_post`, `create_seo_page`, `create_aeo_content` | Posts and pages published to your CMS once approved |
| `schedule_task` | Recurring reports, checks and autopilots |
| `account_status`, `choose_business`, `run_task` | Connected channels and plan, switching business, anything else |

Plus LinkedIn tools (`linkedin_ads`, `linkedin_ads_campaign`, `linkedin_abm_campaign`, `linkedin_ads_report`,
`linkedin_forecast`). `sprites-mcp tools` prints the live list.

Requires a Sprites account: plans start at $29/month with a 7-day trial for $1 ([pricing](https://www.sprites.ai/pricing)).
MIT licensed. Source: [sprites-ai/sprites-mcp-python](https://github.com/sprites-ai/sprites-mcp-python).
