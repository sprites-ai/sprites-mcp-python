from unittest.mock import AsyncMock

from llama_index.core.tools import FunctionTool
from llama_index.tools.mcp import BasicMCPClient, McpToolSpec
from mcp.types import CallToolResult, ListToolsResult, TextContent, Tool

from llama_index.tools.sprites_ai import SpritesToolSpec
from llama_index.tools.sprites_ai.base import DEFAULT_TIMEOUT_SECONDS

SCHEMA = {
    "type": "object",
    "properties": {"goal": {"type": "string"}, "channel": {"type": "string"}},
    "required": ["goal"],
}


def fake_client():
    client = AsyncMock()
    client.list_tools.return_value = ListToolsResult(
        tools=[
            Tool(name="analyze", description="Read performance", inputSchema=SCHEMA),
            Tool(name="research", description="Competitors and keywords", inputSchema=SCHEMA),
        ]
    )
    client.call_tool.return_value = CallToolResult(
        content=[TextContent(type="text", text="Three rivals launched new video ads.")]
    )
    return client


def test_is_a_mcp_tool_spec():
    assert issubclass(SpritesToolSpec, McpToolSpec)


def test_default_client_points_at_sprites_with_oauth(tmp_path, monkeypatch):
    monkeypatch.delenv("SPRITES_MCP_URL", raising=False)
    spec = SpritesToolSpec(token_dir=tmp_path, open_browser=False)
    assert isinstance(spec.client, BasicMCPClient)
    assert spec.client.command_or_url == "https://mcp.sprites.ai/mcp"
    assert spec.client.auth.context.server_url == "https://mcp.sprites.ai/mcp"
    assert spec.client.timeout == DEFAULT_TIMEOUT_SECONDS


async def test_tools_from_server():
    tools = await SpritesToolSpec(client=fake_client()).to_tool_list_async()
    assert [t.metadata.name for t in tools] == ["analyze", "research"]
    assert all(isinstance(t, FunctionTool) for t in tools)


async def test_allowed_tools_filter():
    tools = await SpritesToolSpec(["research"], client=fake_client()).to_tool_list_async()
    assert [t.metadata.name for t in tools] == ["research"]


async def test_tool_call_reaches_server():
    client = fake_client()
    (research,) = await SpritesToolSpec(["research"], client=client).to_tool_list_async()
    out = await research.acall(goal="What are my competitors running?")
    client.call_tool.assert_awaited_once()
    assert client.call_tool.await_args.args[0] == "research"
    assert "Three rivals" in str(out)
