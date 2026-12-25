import stat

import pytest
from cryptography.fernet import Fernet

from oauth_token_manager import storage


@pytest.fixture
def store(tmp_path):
    return storage.TokenStore(Fernet.generate_key(), tmp_path / "tokens.json")


def test_tokens_are_encrypted_and_can_be_read_back(store):
    store.save("my-access", "my-refresh")
    assert "my-access" not in store.tokens_file.read_text()
    assert store.load() == {"access_token": "my-access", "refresh_token": "my-refresh"}
    assert stat.S_IMODE(store.tokens_file.stat().st_mode) == 0o600


def test_missing_refresh_token_is_none(store):
    store.save("my-access")
    assert store.load()["refresh_token"] is None


def test_create_key_never_overwrites(tmp_path):
    path = tmp_path / "secret.key"
    storage.create_key(path)
    storage.TokenStore.from_key_file(path)
    with pytest.raises(FileExistsError):
        storage.create_key(path)


def test_state_must_come_from_this_server_and_be_recent(store, monkeypatch):
    other = storage.TokenStore(Fernet.generate_key())
    assert store.is_valid_state(store.create_state())
    assert not store.is_valid_state("")
    assert not store.is_valid_state(other.create_state())
    monkeypatch.setattr(storage, "STATE_MAX_AGE_SECONDS", -1)
    assert not store.is_valid_state(store.create_state())
