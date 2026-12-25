"""Settings, read from environment variables or a .env file."""
import os
from dataclasses import dataclass, field

from dotenv import load_dotenv


class ConfigError(Exception):
    pass


@dataclass(frozen=True)
class Settings:
    client_id: str
    client_secret: str = field(repr=False)
    redirect_uri: str
    sendgrid_api_key: str = field(repr=False)
    sender_email: str
    client_email: str
    auth_url: str = "https://accounts.google.com/o/oauth2/v2/auth"
    token_url: str = "https://oauth2.googleapis.com/token"
    scope: str = "https://www.googleapis.com/auth/drive.readonly"
    company_name: str = "Propeller"


REQUIRED = {
    "client_id": "OAUTH_CLIENT_ID",
    "client_secret": "OAUTH_CLIENT_SECRET",
    "redirect_uri": "OAUTH_REDIRECT_URI",
    "sendgrid_api_key": "SENDGRID_API_KEY",
    "sender_email": "SENDER_EMAIL",
    "client_email": "CLIENT_EMAIL",
}
OPTIONAL = {
    "auth_url": "OAUTH_AUTH_URL",
    "token_url": "OAUTH_TOKEN_URL",
    "scope": "OAUTH_SCOPE",
    "company_name": "COMPANY_NAME",
}


def load_settings(env_file=".env"):
    load_dotenv(env_file)
    missing = [name for name in REQUIRED.values() if not os.getenv(name)]
    if missing:
        raise ConfigError(f"Missing settings: {', '.join(missing)}. Add them to {env_file}.")
    names = {**REQUIRED, **OPTIONAL}
    return Settings(**{key: os.environ[name] for key, name in names.items() if os.getenv(name)})
