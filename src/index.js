const PAGE = `<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="theme-color" content="#101014">
<title>Continue to Instagram</title>
<style>
*{box-sizing:border-box}body{margin:0;min-height:100vh;display:grid;place-items:center;padding:24px;background:radial-gradient(circle at 20% 10%,#38204d,#101014 55%);color:#fff;font:16px system-ui,sans-serif}
main{width:min(100%,420px);padding:34px 28px;border:1px solid #ffffff20;border-radius:24px;background:#19191feF;box-shadow:0 24px 80px #0008;text-align:center}
.logo{width:68px;height:68px;margin:0 auto 20px;border-radius:20px;background:linear-gradient(135deg,#7654d8,#e13b82,#f4a34d);display:grid;place-items:center;font-size:36px}
h1{font-size:25px;margin:0 0 8px}p{color:#c7c5ce;line-height:1.55}
.notice{margin:22px 0;padding:14px;border-radius:12px;background:#ffffff0d;border:1px solid #ffffff18;font-size:13px;text-align:left}
button{width:100%;border:0;border-radius:12px;padding:15px;background:linear-gradient(100deg,#7654d8,#d83e86);color:white;font-weight:700;font-size:16px;cursor:pointer}
small{display:block;margin-top:18px;color:#9996a3}
</style></head>
<body><main>
<div class="logo" aria-hidden="true">◎</div>
<h1>Continue to Instagram</h1>
<p>You're about to open the official Instagram website.</p>
<div class="notice">Transparency notice: when you tap Continue, this page sends the site owner a basic click notification (time and a random event ID). It does not access your Instagram account, password, cookies, or session.</div>
<button id="continue">Continue to Instagram</button>
<small>You'll be redirected to instagram.com</small>
</main>
<script>
document.getElementById('continue').addEventListener('click', async () => {
 const button=document.getElementById('continue');
 button.disabled=true; button.textContent='Opening Instagram…';
 try { await fetch('/api/click',{method:'POST'}); } catch (_) {}
 location.href='https://www.instagram.com/';
});
</script></body></html>`;

export default {
 async fetch(request, env) {
   const url = new URL(request.url);
   if (request.method === "POST" && url.pathname === "/api/click") {
     const eventId = crypto.randomUUID();
     const occurredAt = new Date().toISOString();
     if (env.MAIL_WEBHOOK_URL && env.NOTIFY_TOKEN) {
       try {
         await fetch(env.MAIL_WEBHOOK_URL, {
           method: "POST",
           headers: { "content-type": "application/json" },
           body: JSON.stringify({ token: env.NOTIFY_TOKEN, eventId, occurredAt })
         });
       } catch (error) {
         console.error("Notification delivery failed", error);
       }
     }
     return Response.json({ ok: true, eventId }, {
       headers: { "Cache-Control": "no-store" }
     });
   }
   if (request.method !== "GET") return new Response("Method not allowed", {status:405});
   return new Response(PAGE, {
     headers: {
       "content-type": "text/html; charset=utf-8",
       "cache-control": "no-store",
       "x-content-type-options": "nosniff",
       "referrer-policy": "no-referrer",
       "content-security-policy": "default-src 'self'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; connect-src 'self'; base-uri 'none'; frame-ancestors 'none'"
     }
   });
 }
};
