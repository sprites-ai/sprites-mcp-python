import asyncio
import socket

import pytest

from sprites_mcp.compat import MCP_V2
from sprites_mcp.loopback import LoopbackCallback, OAuthCallbackError


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


async def http_get(port: int, path: str) -> str:
    reader, writer = await asyncio.open_connection("127.0.0.1", port)
    writer.write(f"GET {path} HTTP/1.1\r\nHost: 127.0.0.1\r\n\r\n".encode())
    await writer.drain()
    data = await reader.read()
    writer.close()
    return data.decode()


def code_and_state(result):
    return (result.code, result.state) if MCP_V2 else result


async def test_redirect_opens_browser_and_callback_returns_code():
    opened = []
    cb = LoopbackCallback(port=free_port(), opener=lambda url: opened.append(url) or True)
    await cb.redirect_handler("https://auth.example.test/authorize?x=1")
    assert opened == ["https://auth.example.test/authorize?x=1"]
    waiter = asyncio.create_task(cb.callback_handler())
    response = await http_get(cb.port, "/callback?code=abc&state=xyz")
    assert response.startswith("HTTP/1.1 200")
    assert "connected to Sprites" in response
    assert code_and_state(await waiter) == ("abc", "xyz")


async def test_no_browser_mode_only_prints(capsys):
    opened = []
    cb = LoopbackCallback(port=free_port(), open_browser=False, opener=opened.append)
    await cb.redirect_handler("https://auth.example.test/authorize")
    assert opened == []
    assert "https://auth.example.test/authorize" in capsys.readouterr().err
    await cb.stop()


async def test_error_redirect_raises():
    cb = LoopbackCallback(port=free_port(), open_browser=False)
    await cb.redirect_handler("https://auth.example.test/authorize")
    waiter = asyncio.create_task(cb.callback_handler())
    response = await http_get(cb.port, "/callback?error=access_denied&error_description=Denied")
    assert response.startswith("HTTP/1.1 400")
    with pytest.raises(OAuthCallbackError, match="Denied"):
        await waiter


async def test_unrelated_paths_are_ignored():
    cb = LoopbackCallback(port=free_port(), open_browser=False)
    await cb.start()
    assert (await http_get(cb.port, "/favicon.ico")).startswith("HTTP/1.1 404")
    waiter = asyncio.create_task(cb.callback_handler())
    await http_get(cb.port, "/callback?code=c&state=s")
    assert code_and_state(await waiter) == ("c", "s")


async def test_listener_released_after_callback():
    port = free_port()
    cb = LoopbackCallback(port=port, open_browser=False)
    await cb.start()
    waiter = asyncio.create_task(cb.callback_handler())
    await http_get(port, "/callback?code=c&state=s")
    await waiter
    with pytest.raises(OSError):
        await asyncio.open_connection("127.0.0.1", port)


async def test_timeout():
    cb = LoopbackCallback(port=free_port(), open_browser=False, timeout=0.05)
    await cb.start()
    with pytest.raises(asyncio.TimeoutError):
        await cb.callback_handler()
