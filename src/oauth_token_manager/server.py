"""Web server for the authorization flow: python -m oauth_token_manager.server"""
import logging
from html import escape

import uvicorn
from fastapi import FastAPI
from fastapi.responses import HTMLResponse

from oauth_token_manager.config import ConfigError, load_settings
from oauth_token_manager.email_sender import build_authorization_email, send_email
from oauth_token_manager.oauth import TokenExchangeError, build_authorization_url, exchange_code
from oauth_token_manager.storage import TokenStore

logger = logging.getLogger(__name__)


def create_app(settings, store):
    app = FastAPI(title="OAuth2 Access Token Manager")

    @app.get("/send-auth-email", response_class=HTMLResponse)
    def send_auth_email():
        link = build_authorization_url(settings.auth_url, settings.client_id, settings.redirect_uri,
                                       settings.scope, store.create_state())
        subject, html = build_authorization_email(settings.company_name, link)
        try:
            send_email(settings.sendgrid_api_key, settings.sender_email, settings.client_email, subject, html)
        except Exception as error:  # SendGrid raises many different error types
            logger.error("Could not send email: %s", error)
            return HTMLResponse("❌ Failed to send email. See the server log.", status_code=502)
        return HTMLResponse(f"✅ Authorization email sent to {escape(settings.client_email)}.")

    @app.get("/", response_class=HTMLResponse)
    def handle_oauth_redirect(code: str = "", state: str = "", error: str = ""):
        if error:
            return HTMLResponse(f"❌ Authorization was not granted: {escape(error)}", status_code=400)
        if not code:
            return HTMLResponse("❌ No code found in request. Use /send-auth-email first.", status_code=400)
        if not store.is_valid_state(state):
            return HTMLResponse("❌ This link is invalid or expired. Request a new email.", status_code=400)
        try:
            tokens = exchange_code(settings.token_url, settings.client_id, settings.client_secret,
                                   settings.redirect_uri, code)
        except TokenExchangeError as failure:
            logger.error("Token exchange failed: %s", failure)
            return HTMLResponse(f"❌ Token exchange failed: {escape(str(failure))}", status_code=502)

        store.save(tokens["access_token"], tokens.get("refresh_token"))
        logger.info("Tokens saved to %s", store.tokens_file)
        if not tokens.get("refresh_token"):
            logger.warning("The provider did not send a refresh token")
        return HTMLResponse("✅ Tokens saved securely. You can close this page.")

    return app


def main():
    logging.basicConfig(level=logging.INFO)
    try:
        app = create_app(load_settings(), TokenStore.from_key_file())
    except ConfigError as error:
        raise SystemExit(str(error))
    except FileNotFoundError:
        raise SystemExit("secret.key not found. Run: python -m oauth_token_manager.generate_key")
    # The access log would print authorization codes, so it is off.
    uvicorn.run(app, host="127.0.0.1", port=8000, access_log=False)


if __name__ == "__main__":
    main()
