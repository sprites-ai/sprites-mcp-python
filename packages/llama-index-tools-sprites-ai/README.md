# Sprites AI tool for LlamaIndex

`llama-index-tools-sprites-ai` gives a LlamaIndex agent the tools of [Sprites](https://www.sprites.ai), the AI ads
agent: analyze, optimize and launch campaigns on Google, Meta, Microsoft, LinkedIn, TikTok and Reddit, research
competitors and keywords, make ad creatives (video included) and write SEO and AEO pages. Every change Sprites
proposes waits for your approval.

```bash
pip install llama-index-tools-sprites-ai
```

```python
from llama_index.core.agent.workflow import FunctionAgent
from llama_index.llms.openai import OpenAI
from llama_index.tools.sprites_ai import SpritesToolSpec

tools = await SpritesToolSpec(allowed_tools=["analyze", "optimize", "research"]).to_tool_list_async()
agent = FunctionAgent(tools=tools, llm=OpenAI(model="gpt-4.1"))
print(await agent.run("Which of my Meta ad sets should get more budget this week?"))
```

The first tool call opens your browser to sign in to Sprites (OAuth 2.1 with PKCE, no API key). The token is
cached in `~/.sprites/` and refreshed automatically. Pass `open_browser=False` to print the sign-in URL instead.

`SpritesToolSpec` is a `McpToolSpec` for the hosted server at `https://mcp.sprites.ai/mcp`, with a 10-minute
tool timeout because Sprites reads the account before it answers. Key tools: `analyze`, `optimize`, `research`,
`create_creative`, `launch`, `change`, `write_seo_blog_post`, `create_seo_page`, `create_aeo_content`,
`schedule_task`, `account_status`.

Requires a Sprites account: plans start at $29/month with a 7-day trial for $1 ([pricing](https://www.sprites.ai/pricing)).
MIT licensed. Source: [sprites-ai/sprites-mcp-python](https://github.com/sprites-ai/sprites-mcp-python).
