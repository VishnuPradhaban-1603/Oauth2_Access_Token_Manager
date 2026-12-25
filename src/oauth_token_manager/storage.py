"""Encrypted storage for tokens, and the key that protects them."""
import json
import os
from pathlib import Path

from cryptography.fernet import Fernet, InvalidToken

KEY_FILE = Path("secret.key")
TOKENS_FILE = Path("encrypted_tokens.json")
STATE_MAX_AGE_SECONDS = 7 * 24 * 60 * 60


def _open_private(path, flags):
    """Open a file for writing that only the current user can read."""
    return os.fdopen(os.open(path, os.O_WRONLY | os.O_CREAT | flags, 0o600), "wb")


def create_key(path=KEY_FILE):
    """Create a new key. Fails if one exists, since replacing it loses saved tokens."""
    with _open_private(path, os.O_EXCL) as f:
        f.write(Fernet.generate_key())


class TokenStore:
    def __init__(self, key, tokens_file=TOKENS_FILE):
        self._fernet = Fernet(key)
        self.tokens_file = Path(tokens_file)

    @classmethod
    def from_key_file(cls, key_file=KEY_FILE, tokens_file=TOKENS_FILE):
        return cls(Path(key_file).read_bytes(), tokens_file)

    def save(self, access_token, refresh_token=None):
        tokens = {"access_token": access_token, "refresh_token": refresh_token}
        encrypted = {name: self._fernet.encrypt(value.encode()).decode() if value else None
                     for name, value in tokens.items()}
        with _open_private(self.tokens_file, os.O_TRUNC) as f:
            f.write(json.dumps(encrypted).encode())

    def load(self):
        encrypted = json.loads(self.tokens_file.read_text())
        return {name: self._fernet.decrypt(value).decode() if value else None
                for name, value in encrypted.items()}

    def create_state(self):
        """Make a value only this server could have made, to put in the authorization link."""
        return self._fernet.encrypt(b"oauth-state").decode()

    def is_valid_state(self, state):
        try:
            return self._fernet.decrypt(state, ttl=STATE_MAX_AGE_SECONDS) == b"oauth-state"
        except InvalidToken:
            return False
