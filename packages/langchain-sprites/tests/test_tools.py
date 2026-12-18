from unittest.mock import AsyncMock, patch

import pytest
from langchain_core.tools import BaseTool
from mcp.types import CallToolResult, ListToolsResult, TextContent, Tool

from langchain_sprites import SpritesToolkit, get_sprites_tools, sprites_connection
from langchain_sprites import tools as tools_module

SCHEMA = {
    "type": "object",
    "properties": {"goal": {"type": "string"}, "today": {"type": "string"}},
    "required": ["goal"],
}


def fake_session():
    session = AsyncMock()
    session.list_tools.return_value = ListToolsResult(
        tools=[
            Tool(name="analyze", description="Read performance", inputSchema=SCHEMA),
            Tool(name="optimize", description="Find and fix waste", inputSchema=SCHEMA),
            Tool(name="launch", description="Launch a campaign", inputSchema=SCHEMA),
        ]
    )
    session.call_tool.return_value = CallToolResult(
        content=[TextContent(type="text", text="Spend is up 12% week over week.")]
    )
    return session


def test_connection_is_streamable_http_with_oauth(tmp_path, monkeypatch):
    monkeypatch.delenv("SPRITES_MCP_URL", raising=False)
    conn = sprites_connection(token_dir=tmp_path, open_browser=False)
    assert conn["transport"] == "streamable_http"
    assert conn["url"] == "https://mcp.sprites.ai/mcp"
    assert conn["auth"].context.server_url == "https://mcp.sprites.ai/mcp"


async def test_toolkit_converts_mcp_tools():
    session = fake_session()
    async with SpritesToolkit(session=session) as toolkit:
        tools = toolkit.get_tools()
    assert [t.name for t in tools] == ["analyze", "optimize", "launch"]
    assert all(isinstance(t, BaseTool) for t in tools)
    assert tools[0].description == "Read performance"
    assert set(tools[0].args) == {"goal", "today"}


async def test_toolkit_tool_calls_the_session():
    session = fake_session()
    async with SpritesToolkit(["analyze"], session=session) as toolkit:
        (analyze,) = toolkit.get_tools()
        out = await analyze.ainvoke({"goal": "How are my Google Ads doing?"})
    session.call_tool.assert_awaited_once()
    name, args = session.call_tool.await_args.args[:2]
    assert name == "analyze"
    assert args == {"goal": "How are my Google Ads doing?"}
    assert "Spend is up 12%" in str(out)


async def test_unknown_tool_name_is_an_error():
    with pytest.raises(ValueError, match="no tools named: nope"):
        async with SpritesToolkit(["analyze", "nope"], session=fake_session()):
            pass


def test_get_tools_outside_context_is_an_error():
    with pytest.raises(RuntimeError):
        SpritesToolkit().get_tools()


async def test_get_sprites_tools_uses_per_call_connection(tmp_path):
    loaded = [AsyncMock(spec=BaseTool), AsyncMock(spec=BaseTool)]
    loaded[0].name, loaded[1].name = "analyze", "research"
    with patch.object(tools_module, "load_mcp_tools", AsyncMock(return_value=loaded)) as load:
        tools = await get_sprites_tools(["research"], token_dir=tmp_path, open_browser=False)
    assert [t.name for t in tools] == ["research"]
    session_arg = load.await_args.args[0]
    connection = load.await_args.kwargs["connection"]
    assert session_arg is None
    assert connection["url"] == "https://mcp.sprites.ai/mcp"
    assert connection["auth"] is not None
