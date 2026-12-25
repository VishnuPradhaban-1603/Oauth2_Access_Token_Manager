"""Create the encryption key: python -m oauth_token_manager.generate_key"""
from oauth_token_manager.storage import KEY_FILE, create_key

if __name__ == "__main__":
    try:
        create_key()
        print(f"Created {KEY_FILE}. Back it up: saved tokens can't be read without it.")
    except FileExistsError:
        raise SystemExit(f"{KEY_FILE} already exists. Replacing it would make saved tokens unreadable.")
