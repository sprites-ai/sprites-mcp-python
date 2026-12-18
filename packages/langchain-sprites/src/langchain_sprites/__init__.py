"""LangChain tools for Sprites, the AI ads agent (https://www.sprites.ai).

Sprites makes your ads (video included) and runs them on Google, Meta, Microsoft, LinkedIn,
TikTok and Reddit. These tools reach the hosted Sprites MCP server; every change Sprites
proposes waits for your approval.
"""

__version__ = "0.1.0"

from langchain_sprites.tools import (  # noqa: E402
    SpritesToolkit,
    get_sprites_tools,
    sprites_connection,
)

__all__ = ["SpritesToolkit", "__version__", "get_sprites_tools", "sprites_connection"]
