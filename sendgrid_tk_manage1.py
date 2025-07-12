from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
import requests
from cryptography.fernet import Fernet
import json
import os
from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail

app = FastAPI()

# ------------------- ENCRYPTION SETUP -------------------
with open("secret.key", "rb") as f:
    key = f.read()

fernet = Fernet(key)

# ------------------- CONFIG -------------------
CLIENT_ID = ""  #--> your app client id goes here
CLIENT_SECRET = ""#--> your app client secret goes here
REDIRECT_URI = ""   #--> your app redirect URI goes here
TOKEN_URL = ""   # ---> your token url goes here for example for google oauth authorization, this will be token_url https://oauth2.googleapis.com/token



SENDGRID_API_KEY = ""  # sendgrip_Api_Key or any email delivery client api key goes here
SENDER_EMAIL = ""    # Emaild Id --> This email id should be the one for which the email delivery client's api is generated.
CLIENT_EMAIL = ""# Emaild Id 

# ------------------- SEND AUTH EMAIL -------------------
@app.get("/send-auth-email", response_class=HTMLResponse)
async def send_auth_email():
    auth_url = (
        "https://accounts.google.com/o/oauth2/v2/auth"
        f"?client_id={CLIENT_ID}"
        f"&redirect_uri={REDIRECT_URI}"
        "&response_type=code"
        "&scope=https://www.googleapis.com/auth/drive.readonly"
        "&access_type=offline"
        "&prompt=consent"
    )

    subject = "Action Required: Authorize Propeller to Access Your Google Account"
    body = f"""
    <p>Dear Client,</p>
    <p>To ensure uninterrupted syncing, please authorize Propeller to securely access your Google account.</p>
    <p>
        <a href="{auth_url}" style="
            background-color: #28a745;
            color: white;
            padding: 10px 15px;
            text-decoration: none;
            border-radius: 5px;
            font-weight: bold;">
            Click here to Authorize Now
        </a>
    </p>
    <p>This process will take only 2-3 minutes.</p>
    <p>Thank you,<br>Propeller Team</p>
    """

    message = Mail(
        from_email=SENDER_EMAIL,
        to_emails=CLIENT_EMAIL,
        subject=subject,
        html_content=body
    )

    try:
        sg = SendGridAPIClient(SENDGRID_API_KEY)
        response = sg.send(message)
        print(f"✅ Email sent: Status Code {response.status_code}")
        return HTMLResponse(content=f"✅ Authorization email sent successfully to {CLIENT_EMAIL}.", status_code=200)
    except Exception as e:
        print(f"❌ Failed to send email: {e}")
        return HTMLResponse(content=f"❌ Failed to send email: {e}", status_code=500)

# ------------------- HANDLE OAUTH REDIRECT -------------------
@app.get("/", response_class=HTMLResponse)
async def handle_oauth_redirect(request: Request):
    code = request.query_params.get("code")
    if not code:
        return HTMLResponse(content="❌ No code found in request. Please use /send-auth-email first.", status_code=400)

    data = {
        "code": code,
        "client_id": CLIENT_ID,
        "client_secret": CLIENT_SECRET,
        "redirect_uri": REDIRECT_URI,
        "grant_type": "authorization_code"
    }

    response = requests.post(TOKEN_URL, data=data)
    tokens = response.json()

    if "access_token" not in tokens:
        return HTMLResponse(content=f"❌ Token exchange failed: {tokens}", status_code=500)

    access_token = tokens["access_token"]
    refresh_token = tokens.get("refresh_token", "NO_REFRESH_TOKEN_RECEIVED")

    enc_access_token = fernet.encrypt(access_token.encode())
    enc_refresh_token = fernet.encrypt(refresh_token.encode())

    with open("encrypted_tokens.json", "w") as f:
        json.dump({
            "access_token": enc_access_token.decode(),
            "refresh_token": enc_refresh_token.decode()
        }, f)

    print(f"✅ Tokens saved to encrypted_tokens.json and printed below:")
    print(f"Access Token: {fernet.decrypt(enc_access_token).decode()}")
    print(f"Refresh Token: {fernet.decrypt(enc_refresh_token).decode()}")

    return HTMLResponse(content="""
    ✅ Tokens exchanged and saved securely.<br>
    You may stop the server now.
    """, status_code=200)