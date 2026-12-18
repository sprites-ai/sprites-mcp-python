import pytest

from sprites_mcp import SPRITES_MCP_URL, oauth_provider, server_url
from sprites_mcp.cli import main


def test_default_server_url(monkeypatch):
    monkeypatch.delenv("SPRITES_MCP_URL", raising=False)
    assert server_url() == SPRITES_MCP_URL == "https://mcp.sprites.ai/mcp"


def test_server_url_override(monkeypatch):
    monkeypatch.setenv("SPRITES_MCP_URL", "https://staging.example.test/mcp")
    assert server_url() == "https://staging.example.test/mcp"


def test_provider_registers_public_pkce_client(tmp_path, monkeypatch):
    monkeypatch.delenv("SPRITES_OAUTH_PORT", raising=False)
    provider = oauth_provider(token_dir=tmp_path, open_browser=False)
    meta = provider.context.client_metadata
    assert [str(u) for u in meta.redirect_uris] == ["http://127.0.0.1:33418/callback"]
    assert meta.token_endpoint_auth_method == "none"
    assert set(meta.grant_types) == {"authorization_code", "refresh_token"}
    assert provider.context.server_url == "https://mcp.sprites.ai/mcp"


def test_provider_port_from_env(tmp_path, monkeypatch):
    monkeypatch.setenv("SPRITES_OAUTH_PORT", "40123")
    provider = oauth_provider(token_dir=tmp_path, open_browser=False)
    assert str(provider.context.client_metadata.redirect_uris[0]) == "http://127.0.0.1:40123/callback"


def test_cli_logout(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("SPRITES_HOME", str(tmp_path))
    assert main(["logout"]) == 0
    assert "No cached sign-in" in capsys.readouterr().out


def test_cli_requires_command():
    with pytest.raises(SystemExit):
        main([])
