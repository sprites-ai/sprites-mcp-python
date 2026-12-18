# LlamaIndex / LlamaHub listing (prepared, not submitted)

LlamaIndex stopped accepting new integration packages in run-llama/llama_index (CONTRIBUTING.md: publish
independently on PyPI). llamahub.ai now redirects readers to developers.llamaindex.ai's community integrations.
The PyPI name `llama-index-tools-sprites` belongs to an unrelated project, so this package is
`llama-index-tools-sprites-ai` (import path `llama_index.tools.sprites_ai`).

The package's `pyproject.toml` carries the `[tool.llamahub]` block (`import_path`, `class_authors`) that LlamaHub's
indexer reads.

## Listing text

- **Name:** Sprites AI
- **Package:** `llama-index-tools-sprites-ai`
- **Type:** Tool spec (`SpritesToolSpec`)
- **One line:** The AI ads agent as LlamaIndex tools: analyze, optimize and launch Google, Meta, LinkedIn, TikTok, Reddit and Microsoft ads, every change approved by you.
- **Description:** `SpritesToolSpec` connects a LlamaIndex agent to the hosted Sprites MCP server (`https://mcp.sprites.ai/mcp`) with OAuth sign-in and no API key. The agent can read performance across every connected ad account, find wasted spend, launch campaigns, make image and video ads, research competitors and keywords, and publish SEO and AEO pages, each change proposed as an approval card.
- **Install:** `pip install llama-index-tools-sprites-ai`
- **Docs:** https://github.com/sprites-ai/sprites-mcp-python/tree/main/packages/llama-index-tools-sprites-ai#readme
- **Homepage:** https://www.sprites.ai/mcp
- **Tags:** tools, mcp, marketing, advertising, google-ads, meta-ads, linkedin-ads, tiktok-ads
