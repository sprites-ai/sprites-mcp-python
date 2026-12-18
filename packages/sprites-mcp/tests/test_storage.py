import stat
import time

import pytest
from mcp.shared.auth import OAuthClientInformationFull, OAuthToken

from sprites_mcp import FileTokenStorage, logout
from sprites_mcp.client import SpritesOAuth, oauth_provider

URL = "https://mcp.sprites.ai/mcp"


@pytest.fixture
def storage(tmp_path):
    return FileTokenStorage(URL, tmp_path / "sprites")


async def test_empty_cache_returns_nothing(storage):
    assert await storage.get_tokens() is None
    assert await storage.get_client_info() is None


async def test_tokens_round_trip_owner_only(storage):
    await storage.set_tokens(OAuthToken(access_token="a", refresh_token="r", expires_in=3600))
    token = await storage.get_tokens()
    assert token.access_token == "a"
    assert token.refresh_token == "r"
    assert 3590 <= token.expires_in <= 3600
    assert stat.S_IMODE(storage.path.stat().st_mode) == 0o600
    assert stat.S_IMODE(storage.directory.stat().st_mode) == 0o700


async def test_expired_token_reports_zero_remaining(storage):
    await storage.set_tokens(OAuthToken(access_token="a", expires_in=60))
    data = storage._read()
    data["expires_at"] = time.time() - 10
    storage._write(data)
    assert (await storage.get_tokens()).expires_in == 0


async def test_client_info_survives_token_write(storage):
    await storage.set_client_info(
        OAuthClientInformationFull(client_id="dcr_1", redirect_uris=["http://127.0.0.1:1/callback"])
    )
    await storage.set_tokens(OAuthToken(access_token="a"))
    assert (await storage.get_client_info()).client_id == "dcr_1"


async def test_corrupt_cache_is_ignored(storage):
    storage.directory.mkdir(parents=True)
    storage.path.write_text("{not json")
    assert await storage.get_tokens() is None


def test_one_file_per_server(tmp_path):
    a = FileTokenStorage(URL, tmp_path)
    b = FileTokenStorage("https://example.test/mcp", tmp_path)
    assert a.path != b.path


async def test_logout_removes_cache(tmp_path):
    storage = FileTokenStorage(URL, tmp_path)
    await storage.set_tokens(OAuthToken(access_token="a"))
    assert logout(URL, token_dir=tmp_path) is True
    assert logout(URL, token_dir=tmp_path) is False


async def test_provider_restores_expiry_from_disk(tmp_path):
    storage = FileTokenStorage(URL, tmp_path)
    await storage.set_tokens(OAuthToken(access_token="a", refresh_token="r", expires_in=60))
    provider = oauth_provider(URL, token_dir=tmp_path, open_browser=False)
    assert isinstance(provider, SpritesOAuth)
    await provider._initialize()
    assert provider.context.current_tokens.access_token == "a"
    assert provider.context.token_expiry_time == pytest.approx(storage.expires_at)
    assert provider.context.is_token_valid()

    data = storage._read()
    data["expires_at"] = time.time() - 1
    storage._write(data)
    stale = oauth_provider(URL, token_dir=tmp_path, open_browser=False)
    await stale._initialize()
    # An expired token is refreshed, not sent and answered with a 401.
    assert not stale.context.is_token_valid()
