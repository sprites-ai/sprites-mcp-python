"""OAuth token cache on disk, so you sign in to Sprites once per machine."""

from __future__ import annotations

import hashlib
import json
import os
import time
from pathlib import Path
from typing import Any

from mcp.shared.auth import OAuthClientInformationFull, OAuthToken


def default_token_dir() -> Path:
    """`$SPRITES_HOME`, else `~/.sprites`."""
    return Path(os.environ.get("SPRITES_HOME") or Path.home() / ".sprites")


class FileTokenStorage:
    """Implements the `mcp` SDK's `TokenStorage` protocol as one JSON file per server URL.

    The file holds the dynamically registered client and the latest tokens. It is written
    owner-only (0600) in an owner-only directory (0700), because the refresh token is a
    long-lived credential for the user's Sprites account.

    Tokens are stored with an absolute expiry: the SDK only knows `expires_in`, which is
    relative to when the token was issued, so a token loaded in a later process would
    otherwise look valid forever and fail with a 401 instead of being refreshed.
    """

    def __init__(self, server_url: str, directory: Path | None = None) -> None:
        self.directory = Path(directory) if directory else default_token_dir()
        digest = hashlib.sha256(server_url.encode("utf-8")).hexdigest()[:16]
        self.path = self.directory / f"oauth-{digest}.json"
        self.server_url = server_url

    def _read(self) -> dict[str, Any]:
        try:
            raw = self.path.read_text(encoding="utf-8")
        except FileNotFoundError:
            return {}
        try:
            data = json.loads(raw)
        except json.JSONDecodeError:
            # A corrupt cache is not fatal: the user signs in again and it is rewritten.
            return {}
        return data if isinstance(data, dict) else {}

    def _write(self, data: dict[str, Any]) -> None:
        self.directory.mkdir(parents=True, exist_ok=True)
        os.chmod(self.directory, 0o700)
        tmp = self.path.with_suffix(".tmp")
        fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump(data, fh, indent=2)
        os.replace(tmp, self.path)

    @property
    def expires_at(self) -> float | None:
        value = self._read().get("expires_at")
        return float(value) if isinstance(value, (int, float)) else None

    async def get_tokens(self) -> OAuthToken | None:
        data = self._read().get("tokens")
        if not data:
            return None
        token = OAuthToken.model_validate(data)
        expires_at = self.expires_at
        if expires_at is not None:
            token.expires_in = max(0, int(expires_at - time.time()))
        return token

    async def set_tokens(self, tokens: OAuthToken) -> None:
        data = self._read()
        data["server_url"] = self.server_url
        data["tokens"] = tokens.model_dump(mode="json", exclude_none=True)
        data["expires_at"] = time.time() + tokens.expires_in if tokens.expires_in else None
        self._write(data)

    async def get_client_info(self) -> OAuthClientInformationFull | None:
        data = self._read().get("client_info")
        return OAuthClientInformationFull.model_validate(data) if data else None

    async def set_client_info(self, client_info: OAuthClientInformationFull) -> None:
        data = self._read()
        data["server_url"] = self.server_url
        data["client_info"] = client_info.model_dump(mode="json", exclude_none=True)
        self._write(data)

    def clear(self) -> bool:
        """Delete the cached client and tokens. Returns whether anything was removed."""
        try:
            self.path.unlink()
        except FileNotFoundError:
            return False
        return True
