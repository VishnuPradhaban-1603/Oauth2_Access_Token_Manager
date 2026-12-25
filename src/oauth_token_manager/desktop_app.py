import tkinter as tk
from tkinter import ttk, scrolledtext
import requests

class OAuthTokenApp:
    def __init__(self, root):
        self.root = root
        self.root.title("OAuth Token Fetcher")
        self.root.geometry("600x500")
        self.root.configure(bg="#E0E0E0")

        # Input fields
        labels = ["Token URL:", "Client ID:", "Client Secret:", "Redirect URI:", "Authorization Code:"]
        self.entries = []

        for i, label in enumerate(labels):
            ttk.Label(root, text=label).grid(row=i, column=0, sticky="e", padx=5, pady=5)
            entry = ttk.Entry(root, width=60)
            entry.grid(row=i, column=1, padx=5, pady=5)
            self.entries.append(entry)

        # Run Button
        self.run_button = ttk.Button(root, text="Fetch Tokens", command=self.fetch_tokens)
        self.run_button.grid(row=len(labels), column=0, columnspan=2, pady=10)

        # Output box
        self.output = scrolledtext.ScrolledText(root, width=70, height=15, wrap=tk.WORD, state="disabled")
        self.output.grid(row=len(labels)+1, column=0, columnspan=2, padx=10, pady=10)

    def fetch_tokens(self):
        token_url = self.entries[0].get().strip()
        client_id = self.entries[1].get().strip()
        client_secret = self.entries[2].get().strip()
        redirect_uri = self.entries[3].get().strip()
        auth_code = self.entries[4].get().strip()

        data = {
            "code": auth_code,
            "client_id": client_id,
            "client_secret": client_secret,
            "redirect_uri": redirect_uri,
            "grant_type": "authorization_code"
        }

        self.output.config(state="normal")
        self.output.delete(1.0, tk.END)

        try:
            self.output.insert(tk.END, "Requesting tokens...\n")
            self.root.update()

            response = requests.post(token_url, data=data)
            response.raise_for_status()
            tokens = response.json()

            access_token = tokens.get("access_token")
            refresh_token = tokens.get("refresh_token")
            expires_in = tokens.get("expires_in")

            self.output.insert(tk.END, "\n✅ Token exchange successful.\n")
            self.output.insert(tk.END, f"Access Token:\n{access_token}\n\n")
            self.output.insert(tk.END, f"Refresh Token:\n{refresh_token}\n\n")
            self.output.insert(tk.END, f"Expires In: {expires_in} seconds\n")
        except Exception as e:
            self.output.insert(tk.END, f"\n❌ Token exchange failed: {e}\n")
            if 'response' in locals():
                self.output.insert(tk.END, f"Response: {response.text}\n")

        self.output.config(state="disabled")

if __name__ == "__main__":
    root = tk.Tk()
    app = OAuthTokenApp(root)
    root.mainloop()