"""The two halves of the OAuth 2.0 authorization code flow."""
from urllib.parse import urlencode

import requests

TIMEOUT_SECONDS = 15


class TokenExchangeError(Exception):
    pass


def build_authorization_url(auth_url, client_id, redirect_uri, scope, state):
    """Return the link the client opens to grant access."""
    return f"{auth_url}?" + urlencode({
        "client_id": client_id,
        "redirect_uri": redirect_uri,
        "response_type": "code",
        "scope": scope,
        "state": state,
        # Google only returns a refresh token when both of these are set.
        "access_type": "offline",
        "prompt": "consent",
    })


def exchange_code(token_url, client_id, client_secret, redirect_uri, code):
    """Swap an authorization code for tokens. Returns the provider's response."""
    try:
        response = requests.post(token_url, timeout=TIMEOUT_SECONDS, data={
            "code": code,
            "client_id": client_id,
            "client_secret": client_secret,
            "redirect_uri": redirect_uri,
            "grant_type": "authorization_code",
        })
    except requests.RequestException as error:
        raise TokenExchangeError(f"Could not reach the provider: {type(error).__name__}") from error
    try:
        tokens = response.json()
    except ValueError as error:
        raise TokenExchangeError(f"Provider sent an unreadable reply (HTTP {response.status_code})") from error

    if not isinstance(tokens, dict) or not response.ok or "access_token" not in tokens:
        # Only pass on the standard error fields, never the whole reply.
        details = tokens if isinstance(tokens, dict) else {}
        reason = details.get("error_description") or details.get("error") or f"HTTP {response.status_code}"
        raise TokenExchangeError(str(reason))
    return tokens
