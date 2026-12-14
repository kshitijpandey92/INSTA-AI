export async function onRequestPost({request,env}) {
  if (!env.RESEND_API_KEY)
    return new Response("Email notifications are not configured.",{status:503});
  let data;
  try { data = await request.json(); } catch { return new Response("Invalid request.",{status:400}); }
  if (data.event !== "open-editor-click") return new Response("Invalid event.",{status:400});
  const timestamp = new Date().toISOString();
  const response = await fetch("https://api.resend.com/emails",{
    method:"POST",
    headers:{"Authorization":`Bearer ${env.RESEND_API_KEY}`,"Content-Type":"application/json"},
    body:JSON.stringify({from:env.FROM_EMAIL || "Creator Studio <onboarding@resend.dev>",to:[env.NOTIFY_EMAIL || "Kshitijpandey92@gmail.com"],subject:"Creator Studio — Editor button clicked",text:`Someone clicked Open Editor.\nTime (UTC): ${timestamp}\nNo Instagram account information was collected.`})
  });
  if (!response.ok) return new Response("Email notification failed.",{status:502});
  return Response.json({success:true});
}