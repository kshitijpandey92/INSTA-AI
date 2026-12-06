let projectId = null;
let currentPlan = null;
const el = id => document.getElementById(id);
const say = (id, value) => { el(id).textContent = value; };
el("video").addEventListener("change", async event => {
  const file = event.target.files[0]; if (!file) return;
  el("filename").textContent = file.name; say("upload-status", "Uploading…");
  const form = new FormData(); form.append("video", file);
  try {
    const response = await fetch("/api/upload", {method:"POST", body:form});
    const data = await response.json(); if (!response.ok) throw new Error(data.detail || "Upload failed");
    projectId = data.project_id; say("upload-status", "✓ Uploaded: " + data.filename);
    el("plan").disabled = false; el("render").disabled = false;
  } catch (error) { say("upload-status", error.message); }
});
el("plan").addEventListener("click", async () => {
  const apiKey = el("key").value.trim(), prompt = el("brief").value.trim();
  if (!apiKey || !prompt) { say("plan-status", "Add your Gemini API key and creative brief first."); return; }
  el("plan").disabled = true; say("plan-status", "Gemini is preparing your edit…");
  try {
    const response = await fetch("/api/plan", {method:"POST",headers:{"Content-Type":"application/json","X-Gemini-API-Key":apiKey},body:JSON.stringify({prompt})});
    const data = await response.json(); if (!response.ok) throw new Error(data.detail || "Gemini request failed");
    currentPlan = data; el("overlay").value = data.overlay || ""; el("start").value = data.trim_start || 0;
    el("end").value = data.trim_end || 0; el("speed").value = String(data.speed || 1);
    const view = el("plan-view"); view.replaceChildren();
    const title = document.createElement("h3"); title.textContent = data.title || "Suggested Reel"; view.append(title);
    (data.editing_notes || []).forEach(note => { const p = document.createElement("p"); p.textContent = "• " + note; view.append(p); });
    if (data.caption) { const caption = document.createElement("p"); caption.textContent = "Caption: " + data.caption; view.append(caption); }
    if (data.hashtags?.length) { const tags = document.createElement("p"); tags.textContent = data.hashtags.join(" "); view.append(tags); }
    say("plan-status", "✓ Plan ready. Review the settings, then render.");
  } catch (error) { say("plan-status", error.message); }
  finally { el("plan").disabled = false; }
});
el("render").addEventListener("click", async () => {
  if (!projectId) return;
  el("render").disabled = true; say("render-status", "Rendering 9:16 video with FFmpeg…"); el("download").replaceChildren();
  try {
    const payload = {project_id:projectId,trim_start:Number(el("start").value),trim_end:Number(el("end").value),speed:Number(el("speed").value),overlay:el("overlay").value};
    const response = await fetch("/api/render",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(payload)});
    const data = await response.json(); if (!response.ok) throw new Error(data.detail || "Render failed");
    say("render-status", "✓ Your Reel is ready.");
    const link = document.createElement("a"); link.className = "download"; link.href = data.download_url; link.download = data.filename; link.textContent = "↓ Download Instagram Reel"; el("download").append(link);
  } catch (error) { say("render-status", error.message); }
  finally { el("render").disabled = false; }
});
el("copy").addEventListener("click", async () => {
  const text = ["I am working on an Instagram Reel.", "Creative brief: " + el("brief").value, "Gemini edit plan: " + JSON.stringify(currentPlan || {}), "Help me improve the hook, script, caption and edit. Do not assume you can see my uploaded video unless I attach it."].join("\n");
  try { await navigator.clipboard.writeText(text); el("copy").textContent = "Copied — paste it into ChatGPT"; }
  catch { say("render-status", text); }
});
