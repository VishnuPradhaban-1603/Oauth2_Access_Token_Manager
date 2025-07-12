# Acc_Token_Management_Mvp


This automation manages access token lifecycle, monitoring, and refresh workflows for OAuth-based integrations (e.g., QBO) across multiple clients. It ensures uninterrupted syncing by sending timely reminders and securely handling reauthorization, reducing manual overhead in token maintenance. For this MVP, i am using google OAuth API (MVP)

What is the Purpose (how's its gonna be useful):

- Set up all client's Intuit's Applications API access (Client ID, Secrect, Refresh Token / Access Token) - forget about the validity of the refresh token , sit back and relax.

- This bot will do CRON automation (currently its not enabled, aka set up) and checks the expiring client's tokens, shoots email to them on (90/50/30/10/3/2/1/0.5 days of remaining valid days)

- Waits for the Auth Code once client reauthorizes request

- Does OAuth Handshake and exchanges that with Intuit to receive the Access (Typically 60 mins validity) & Refresh Token (100 Days validity)


- Updates the Database Tables

Table 1:
   P.Key
| org_id | last_updated | created_at | expires_at | flag_valid_token |
 
 
Table 2:
   F.Key
| org_id | notification_type | reminder_sent_at | received_at | flag_client_not_responded | flag_first_time |
 


Features: 

Store and manage API tokens securely in SQLite3 (tokens.db)
Automatic token expiry checks and proactive alerts
Email notifications using SendGrid for:

For development 

Used the following stack:

– A lightweight access-token management automation
– Using SQLite3 (tokens.db) to store and manage:
	•	OAuth tokens
	•	expiry timestamps
	•	refresh tokens (if applicable)

– SendGrid for:
	•	Notifying you when tokens are about to expire
	•	Sending daily/weekly status emails about token health


File Structure

Token_Management/
├── encrypted_tokens.json
├── log.txt
├── README.md
├── secret.key
├── sendgrid_tk_manage1.py
├── token_manage1.py
└── tokens.db

