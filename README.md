# OAuth2 Access Token Manager

Get a client's permission to use their account, without ever handling their password.

This app emails a client an authorization link, completes the OAuth 2.0
handshake when they approve, and saves their tokens encrypted. It is an MVP that
uses Google as the provider. The long-term goal is to manage tokens for many
clients of services such as QuickBooks Online (Intuit).

## What works today

| Feature | Status |
|---|---|
| Email a client an authorization link (SendGrid) | ✅ Works |
| Exchange the authorization code for tokens | ✅ Works |
| Store tokens encrypted on disk | ✅ Works, one client at a time |
| Desktop window to exchange a code by hand | ✅ Works |
| Refresh expired access tokens | 🔜 Planned |
| Reminder emails before tokens expire | 🔜 Planned |
| Multiple clients in a SQLite database | 🔜 Planned |

## How it works

```mermaid
sequenceDiagram
    participant You
    participant App
    participant Client
    participant Google
    You->>App: Open /send-auth-email
    App->>Client: Email with authorization link
    Client->>Google: Click link and approve
    Google->>App: Redirect to / with a one-time code
    App->>Google: Exchange code + client secret
    Google->>App: Access token + refresh token
    App->>App: Encrypt and save tokens
```

- **Authorization code:** short-lived proof that the client approved. It is useless without your client secret.
- **Access token:** used to call the provider's API. It expires quickly, usually after about an hour.
- **Refresh token:** lasts longer and is used to get new access tokens.

## Setup

You need Python 3.10 or newer, a [Google OAuth client](https://console.cloud.google.com/apis/credentials)
and a [SendGrid](https://sendgrid.com) API key.

**1. Install.** Run these from the project folder:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

**2. Add your settings.** Copy the example, then fill in `.env`:

```bash
cp .env.example .env
```

| Setting | What it is |
|---|---|
| `OAUTH_CLIENT_ID`, `OAUTH_CLIENT_SECRET` | From your Google OAuth client |
| `OAUTH_REDIRECT_URI` | Must exactly match the redirect URI registered with Google |
| `OAUTH_SCOPE` | What access to ask for. The default is read-only Google Drive |
| `OAUTH_AUTH_URL`, `OAUTH_TOKEN_URL` | Provider addresses. The default is Google |
| `SENDGRID_API_KEY` | From your SendGrid account |
| `SENDER_EMAIL` | A sender verified in SendGrid |
| `CLIENT_EMAIL` | The client who should authorize |
| `COMPANY_NAME` | The name shown in the email |

**3. Create the encryption key:**

```bash
python -m oauth_token_manager.generate_key
```

Back up `secret.key`. Saved tokens can't be read without it.

## Run

```bash
python -m oauth_token_manager.server
```

Open <http://localhost:8000/send-auth-email> to send the email. When the client
approves, their tokens are saved to `encrypted_tokens.json`.

The server only accepts connections from your own computer. With a `localhost`
redirect URI, the link must be opened on that computer too. For a client
elsewhere, you need a public HTTPS address that forwards to the app.

To read the saved tokens in your own code:

```python
from oauth_token_manager.storage import TokenStore

tokens = TokenStore.from_key_file().load()
tokens["access_token"]
```

To exchange a code by hand instead:

```bash
python -m oauth_token_manager.desktop_app
```

## Test

```bash
pytest
```

The tests never contact Google or SendGrid.

## Project layout

| Path | Contents |
|---|---|
| `src/oauth_token_manager/server.py` | Web server: sends the email, receives the redirect |
| `src/oauth_token_manager/oauth.py` | Builds the link, exchanges the code |
| `src/oauth_token_manager/storage.py` | Encrypts, saves and loads tokens |
| `src/oauth_token_manager/email_sender.py` | Writes and sends the email |
| `src/oauth_token_manager/config.py` | Reads settings from `.env` |
| `src/oauth_token_manager/desktop_app.py` | Desktop window |
| `src/oauth_token_manager/generate_key.py` | Creates `secret.key` |
| `database/schema.sql` | Tables for the planned features, not used yet |
| `tests/` | Tests |

## Security

- `.env`, `secret.key` and `encrypted_tokens.json` are in `.gitignore`. Never commit or share them.
- Tokens are encrypted with [Fernet](https://cryptography.io/en/latest/fernet/) and are never logged by the server.
- Authorization links carry a signed `state` value that expires after 7 days, so made-up redirects are rejected.
- **Before putting this online:** add a login to `/send-auth-email`. Anyone who can reach that page can send the email. An authorization link can also be used more than once until it expires, and each use replaces the saved tokens.

## Roadmap

1. Store many clients in SQLite, using `database/schema.sql`.
2. Refresh access tokens automatically.
3. Check expiry dates daily and email reminders 90, 50, 30, 10, 3, 2 and 1 days before, and again 12 hours before.
4. Support Intuit (QuickBooks Online).

## Branches

- `main`: stable code
- `development`: finished work is merged and tested here first

Create a branch from `development` for each change and open a pull request into
`development`. When it is tested, open one from `development` to `main`.
