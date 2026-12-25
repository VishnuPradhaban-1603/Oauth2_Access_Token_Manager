"""Desktop window for exchanging a code by hand: python -m oauth_token_manager.desktop_app"""
import tkinter as tk
from tkinter import scrolledtext, ttk

from oauth_token_manager.oauth import TokenExchangeError, exchange_code

FIELDS = {
    "token_url": "Token URL:",
    "client_id": "Client ID:",
    "client_secret": "Client Secret:",
    "redirect_uri": "Redirect URI:",
    "code": "Authorization Code:",
}


class OAuthTokenApp:
    def __init__(self, root):
        self.root = root
        root.title("OAuth Token Fetcher")
        root.geometry("600x500")

        self.entries = {}
        for row, (name, label) in enumerate(FIELDS.items()):
            ttk.Label(root, text=label).grid(row=row, column=0, sticky="e", padx=5, pady=5)
            entry = ttk.Entry(root, width=60, show="*" if name == "client_secret" else "")
            entry.grid(row=row, column=1, padx=5, pady=5)
            self.entries[name] = entry

        ttk.Button(root, text="Fetch Tokens", command=self.fetch_tokens).grid(
            row=len(FIELDS), column=0, columnspan=2, pady=10)
        self.output = scrolledtext.ScrolledText(root, width=70, height=15, wrap=tk.WORD, state="disabled")
        self.output.grid(row=len(FIELDS) + 1, column=0, columnspan=2, padx=10, pady=10)

    def fetch_tokens(self):
        self.show("Requesting tokens...")
        self.root.update()
        try:
            tokens = exchange_code(**{name: entry.get().strip() for name, entry in self.entries.items()})
        except TokenExchangeError as error:
            self.show(f"❌ Token exchange failed: {error}")
            return
        self.show("✅ Token exchange successful.\n\n"
                  f"Access Token:\n{tokens['access_token']}\n\n"
                  f"Refresh Token:\n{tokens.get('refresh_token')}\n\n"
                  f"Expires In: {tokens.get('expires_in')} seconds")

    def show(self, text):
        self.output.config(state="normal")
        self.output.delete("1.0", tk.END)
        self.output.insert(tk.END, text)
        self.output.config(state="disabled")


if __name__ == "__main__":
    window = tk.Tk()
    OAuthTokenApp(window)
    window.mainloop()
