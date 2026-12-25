import logging
from html import unescape
from unittest.mock import Mock
from urllib.parse import parse_qs, urlparse

import pytest
from cryptography.fernet import Fernet
from fastapi.testclient import TestClient

from oauth_token_manager import server
from oauth_token_manager.config import Settings
from oauth_token_manager.storage import TokenStore


@pytest.fixture
def store(tmp_path):
    return TokenStore(Fernet.generate_key(), tmp_path / "tokens.json")


@pytest.fixture
def client(store):
    settings = Settings(client_id="id", client_secret="secret", redirect_uri="http://localhost:8000/",
                        sendgrid_api_key="key", sender_email="from@example.com",
                        client_email="to@example.com")
    return TestClient(server.create_app(settings, store))


def test_full_flow_saves_tokens_and_never_logs_them(client, store, monkeypatch, caplog):
    caplog.set_level(logging.DEBUG)
    send = Mock()
    monkeypatch.setattr(server, "send_email", send)
    monkeypatch.setattr(server, "exchange_code",
                        Mock(return_value={"access_token": "ACCESS", "refresh_token": "REFRESH"}))

    assert client.get("/send-auth-email").status_code == 200
    html = send.call_args.args[-1]
    link = unescape(html.split('href="')[1].split('"')[0])
    state = parse_qs(urlparse(link).query)["state"][0]

    response = client.get("/", params={"code": "abc", "state": state})
    assert response.status_code == 200
    assert store.load() == {"access_token": "ACCESS", "refresh_token": "REFRESH"}
    assert "ACCESS" not in caplog.text + response.text
    assert "REFRESH" not in caplog.text + response.text


@pytest.mark.parametrize("params", [{}, {"code": "abc"}, {"code": "abc", "state": "forged"},
                                    {"error": "access_denied"}])
def test_bad_redirects_are_rejected(client, store, monkeypatch, params):
    exchange = Mock()
    monkeypatch.setattr(server, "exchange_code", exchange)
    assert client.get("/", params=params).status_code == 400
    exchange.assert_not_called()
    assert not store.tokens_file.exists()


def test_error_text_is_escaped(client):
    assert "<script>" not in client.get("/", params={"error": "<script>"}).text


def test_failed_exchange_saves_nothing(client, store, monkeypatch):
    monkeypatch.setattr(server, "exchange_code", Mock(side_effect=server.TokenExchangeError("invalid_grant")))
    response = client.get("/", params={"code": "abc", "state": store.create_state()})
    assert response.status_code == 502 and "invalid_grant" in response.text
    assert not store.tokens_file.exists()


def test_email_failure_is_reported(client, monkeypatch):
    monkeypatch.setattr(server, "send_email", Mock(side_effect=RuntimeError("bad key")))
    response = client.get("/send-auth-email")
    assert response.status_code == 502 and "bad key" not in response.text
