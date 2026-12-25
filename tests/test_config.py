import pytest

from oauth_token_manager import config


@pytest.fixture(autouse=True)
def clean_environment(monkeypatch):
    # Setting first makes monkeypatch undo whatever load_dotenv adds.
    for name in [*config.REQUIRED.values(), *config.OPTIONAL.values()]:
        monkeypatch.setenv(name, "")
        monkeypatch.delenv(name)


def test_missing_settings_are_named(tmp_path):
    with pytest.raises(config.ConfigError, match="OAUTH_CLIENT_ID.*CLIENT_EMAIL"):
        config.load_settings(tmp_path / ".env")


def test_reads_env_file_and_hides_secrets(tmp_path):
    env = tmp_path / ".env"
    env.write_text("".join(f"{name}=value-{name}\n" for name in config.REQUIRED.values()))
    settings = config.load_settings(env)
    assert settings.client_id == "value-OAUTH_CLIENT_ID"
    assert settings.token_url == "https://oauth2.googleapis.com/token"
    assert "value-OAUTH_CLIENT_SECRET" not in repr(settings)
    assert "value-SENDGRID_API_KEY" not in repr(settings)
