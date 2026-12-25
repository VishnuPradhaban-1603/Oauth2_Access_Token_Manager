from unittest.mock import Mock
from urllib.parse import parse_qs, urlparse

import pytest
import requests

from oauth_token_manager import oauth


def exchange(monkeypatch, status=200, **reply):
    post = Mock(return_value=Mock(ok=status < 400, status_code=status, json=Mock(**reply)))
    monkeypatch.setattr(oauth.requests, "post", post)
    return oauth.exchange_code("https://provider/token", "id", "secret", "http://localhost/", "abc"), post


def test_authorization_url_escapes_values():
    url = oauth.build_authorization_url("https://provider/auth", "id", "http://localhost/?a=1&b=2", "read write", "s")
    query = parse_qs(urlparse(url).query)
    assert query["redirect_uri"] == ["http://localhost/?a=1&b=2"]
    assert query["scope"] == ["read write"]
    assert query["state"] == ["s"]


def test_exchange_returns_tokens(monkeypatch):
    tokens, post = exchange(monkeypatch, return_value={"access_token": "A"})
    assert tokens == {"access_token": "A"}
    assert post.call_args.kwargs["data"]["code"] == "abc"
    assert post.call_args.kwargs["timeout"]


def test_provider_error_is_reported_without_the_full_reply(monkeypatch):
    with pytest.raises(oauth.TokenExchangeError) as error:
        exchange(monkeypatch, 400, return_value={"error": "invalid_grant", "other": "private"})
    assert str(error.value) == "invalid_grant"


def test_reply_that_is_not_json(monkeypatch):
    with pytest.raises(oauth.TokenExchangeError, match="HTTP 500"):
        exchange(monkeypatch, 500, side_effect=ValueError)


@pytest.mark.parametrize("url", ["", "http://127.0.0.1:1/token"])
def test_bad_or_unreachable_url(url):
    with pytest.raises(oauth.TokenExchangeError, match="Could not reach"):
        oauth.exchange_code(url, "id", "secret", "http://localhost/", "abc")
