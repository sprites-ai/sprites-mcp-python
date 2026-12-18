"""Loopback redirect for the OAuth authorization code flow (RFC 8252 section 7.3).

The browser is sent to Sprites' sign-in page; after the user approves, Sprites redirects
to `http://127.0.0.1:<port>/callback`, where this small server reads the code and state.
"""

from __future__ import annotations

import asyncio
import html
import sys
import webbrowser
from collections.abc import Callable
from urllib.parse import parse_qs, urlparse

from typing import Any

from sprites_mcp.compat import callback_result

DEFAULT_PORT = 33418
CALLBACK_PATH = "/callback"

_PAGE = """<!doctype html><html><head><meta charset="utf-8"><title>Sprites</title>
<style>body{{font-family:system-ui,sans-serif;display:grid;place-items:center;height:100vh;margin:0}}
main{{text-align:center;max-width:28rem}}</style></head>
<body><main><h1>{title}</h1><p>{body}</p></main></body></html>"""


class OAuthCallbackError(RuntimeError):
    """The authorization server redirected back with an error instead of a code."""


class LoopbackCallback:
    """Serves one OAuth redirect on 127.0.0.1 and hands its parameters to the SDK.

    `redirect_handler` starts the listener before opening the browser, so the redirect can
    never arrive before something is listening. `callback_handler` waits for it, then stops
    the listener.
    """

    def __init__(
        self,
        port: int = DEFAULT_PORT,
        host: str = "127.0.0.1",
        open_browser: bool = True,
        timeout: float = 300.0,
        opener: Callable[[str], bool] = webbrowser.open,
    ) -> None:
        self.host = host
        self.port = port
        self.open_browser = open_browser
        self.timeout = timeout
        self._opener = opener
        self._server: asyncio.base_events.Server | None = None
        self._result: asyncio.Future[Any] | None = None

    @property
    def redirect_uri(self) -> str:
        return f"http://{self.host}:{self.port}{CALLBACK_PATH}"

    async def start(self) -> None:
        if self._server is not None:
            return
        self._result = asyncio.get_running_loop().create_future()
        self._server = await asyncio.start_server(self._handle, self.host, self.port)

    async def stop(self) -> None:
        if self._server is None:
            return
        self._server.close()
        await self._server.wait_closed()
        self._server = None

    async def redirect_handler(self, authorization_url: str) -> None:
        await self.start()
        print(
            "Sign in to Sprites in your browser to connect. If it did not open, visit:\n"
            f"  {authorization_url}",
            file=sys.stderr,
        )
        if self.open_browser:
            self._opener(authorization_url)

    async def callback_handler(self) -> Any:
        if self._result is None:
            await self.start()
        if self._result is None:  # start() always sets it; this narrows the type.
            raise RuntimeError("loopback listener did not start")
        try:
            return await asyncio.wait_for(self._result, timeout=self.timeout)
        finally:
            await self.stop()
            self._result = None

    async def _handle(self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
        try:
            request_line = (await reader.readline()).decode("latin-1").strip()
            # Drain headers; the request has no body we care about.
            while (await reader.readline()) not in (b"\r\n", b"\n", b""):
                pass
            status, page = self._consume(request_line)
            body = page.encode("utf-8")
            writer.write(
                f"HTTP/1.1 {status}\r\nContent-Type: text/html; charset=utf-8\r\n"
                f"Content-Length: {len(body)}\r\nConnection: close\r\n\r\n".encode("latin-1") + body
            )
            await writer.drain()
        finally:
            writer.close()

    def _consume(self, request_line: str) -> tuple[str, str]:
        parts = request_line.split(" ")
        if len(parts) < 2 or parts[0] != "GET":
            return "405 Method Not Allowed", _PAGE.format(title="Not allowed", body="")
        target = urlparse(parts[1])
        if target.path != CALLBACK_PATH:
            return "404 Not Found", _PAGE.format(title="Not found", body="")
        params = {k: v[0] for k, v in parse_qs(target.query).items() if v}
        future = self._result
        if "error" in params:
            message = params.get("error_description") or params["error"]
            if future is not None and not future.done():
                future.set_exception(OAuthCallbackError(message))
            return "400 Bad Request", _PAGE.format(
                title="Sign-in did not complete", body=html.escape(message)
            )
        if "code" not in params:
            return "400 Bad Request", _PAGE.format(title="Missing code", body="")
        if future is not None and not future.done():
            future.set_result(
                callback_result(params["code"], params.get("state"), params.get("iss"))
            )
        return "200 OK", _PAGE.format(
            title="You're connected to Sprites",
            body="You can close this tab and go back to your terminal.",
        )
