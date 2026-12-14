# Creator Studio — Cloudflare Pages

A simple, mobile-friendly landing page with an **Open Editor** button. It opens Instagram and can send a click-event email through Resend.

## Deploy from this directory

```bash
cd cloudflare-editor
npx wrangler login
npx wrangler pages project create creator-studio-editor --production-branch main
npx wrangler pages deploy public --project-name creator-studio-editor
```

Cloudflare prints the public `pages.dev` URL after deployment.

## Optional email notifications

Create a Resend account and verify a sender domain. Then set the Pages secrets:

```bash
npx wrangler pages secret put RESEND_API_KEY --project-name creator-studio-editor
npx wrangler pages secret put NOTIFY_EMAIL --project-name creator-studio-editor
npx wrangler pages secret put FROM_EMAIL --project-name creator-studio-editor
```

The email contains only the button-click event and UTC timestamp. Without these secrets, the landing page and Instagram button still work; email notifications remain disabled.

This independent demo does not collect Instagram passwords, session IDs, cookies, or account data and is not affiliated with Instagram.
