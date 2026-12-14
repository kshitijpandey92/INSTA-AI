# InstaNotify

A transparent Instagram redirect page with click notifications. It does **not** collect Instagram passwords, cookies, session IDs, or login tokens.

## What it does
- Shows a clear notice that clicking the button sends a click event to the site owner.
- Opens the official Instagram website.
- Sends a Gmail notification with the click time and a random event ID.
- Does not collect visitor IP addresses, account names, passwords, cookies, or session data.

## Requirements
- Android Termux
- Node.js and npm
- A Cloudflare account
- A Google account for Apps Script email delivery

## 1. Set up Gmail notifications
1. Open https://script.google.com and create a new project.
2. Replace the editor contents with `gmail-notifier.gs` from this repository.
3. In **Project Settings → Script Properties**, add:
   - `NOTIFY_TOKEN` = a long random secret you create
   - `NOTIFY_TO` = `kshitijpandey92@gmail.com`
4. Click **Deploy → New deployment → Web app**.
5. Set **Execute as** to your account and access to **Anyone**.
6. Deploy, authorize the requested Gmail permission, and copy the Web app URL.

## 2. Deploy from Termux
Clone the repository, then run:

```sh
pkg update -y
pkg install -y nodejs-lts git
git clone https://github.com/kshitijpandey92/INSTA-AI.git
cd INSTA-AI
npm install
npx wrangler login
npx wrangler secret put MAIL_WEBHOOK_URL
# Paste the Apps Script Web app URL when prompted
npx wrangler secret put NOTIFY_TOKEN
# Enter the exact same token used in Apps Script Script Properties
npx wrangler deploy
```

Wrangler prints your public `workers.dev` URL.

## 3. Test
Open the URL, read the notice, and tap **Continue to Instagram**. The visitor is redirected to https://www.instagram.com/ and the configured Gmail inbox receives a click notification.

## Privacy
This project records only a click event timestamp and random event ID for the notification. Do not add session-cookie or password collection. Visitors should know that click notifications are sent.
