# Creator Studio — Cloudflare Pages

A mobile-friendly landing page with an **Open Editor** button. Clicking it opens Instagram in a new tab and sends a click-event notification through Resend.

## Deploy

From the repository root:

```bash
cd cloudflare-editor
npx wrangler login
npx wrangler pages project create creator-studio-editor --production-branch main
npx wrangler pages deploy public --project-name creator-studio-editor
```

Cloudflare prints the public `pages.dev` URL after deployment.

## Enable email notifications

The notification recipient is preset to **Kshitijpandey92@gmail.com**. For the simplest test, create/sign in to Resend using that same email address. The project uses Resend's test sender `onboarding@resend.dev` by default, which is suitable for testing delivery to the Resend account's own email address.

Create a Resend API key, then add only this secret to Cloudflare:

```bash
npx wrangler pages secret put RESEND_API_KEY --project-name creator-studio-editor
```

Paste the API key when Wrangler prompts you. Do not put it in GitHub or in website code. Then redeploy:

```bash
npx wrangler pages deploy public --project-name creator-studio-editor
```

For sending from a custom sender address or to a different recipient later, verify a domain in Resend and configure the optional `FROM_EMAIL` and `NOTIFY_EMAIL` secrets.

The notification contains only the button-click event and UTC timestamp. It does not collect Instagram passwords, session IDs, cookies, or account data. This independent demo is not affiliated with Instagram.
