const el = id => document.getElementById(id);
let latestCaption = "";
el("create").addEventListener("click", async () => {
  const topic = el("topic").value.trim();
  const apiKey = el("key").value.trim();
  if (topic.length < 3 || !apiKey) {
    el("status").textContent = "Enter a topic and your Gemini API key first.";
    return;
  }
  const button = el("create");
  button.disabled = true;
  el("result").hidden = true;
  el("status").textContent = "1/3 Gemini is researching the topic and writing your Reel…";
  try {
    const response = await fetch("/api/create", {
      method: "POST",
      headers: {"Content-Type":"application/json", "X-Gemini-API-Key":apiKey},
      body: JSON.stringify({topic})
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || "Reel production failed.");
    el("status").textContent = "2/3 Script and scenes ready. Narration and video have been rendered.";
    el("result-title").textContent = data.title;
    el("hook").textContent = data.hook;
    const scenes = el("scenes");
    scenes.replaceChildren();
    data.scenes.forEach((scene, index) => {
      const card = document.createElement("article");
      card.className = "scene";
      const number = document.createElement("small");
      number.textContent = "SCENE " + String(index + 1).padStart(2, "0");
      const heading = document.createElement("h3");
      heading.textContent = scene.headline;
      const line = document.createElement("p");
      line.textContent = scene.on_screen;
      card.append(number, heading, line);
      scenes.append(card);
    });
    latestCaption = [data.caption, (data.hashtags || []).join(" ")].filter(Boolean).join("\n\n");
    el("caption").textContent = latestCaption;
    const download = document.createElement("a");
    download.className = "download";
    download.href = data.download_url;
    download.download = data.filename;
    download.textContent = "↓ Download your finished Reel (MP4)";
    el("download").replaceChildren(download);
    el("result").hidden = false;
    el("status").textContent = "✓ Your Reel is ready — " + data.format + ", about " + data.duration_seconds + " seconds.";
  } catch (error) {
    el("status").textContent = error.message;
  } finally {
    button.disabled = false;
  }
});
el("copy-caption").addEventListener("click", async () => {
  try {
    await navigator.clipboard.writeText(latestCaption);
    el("copy-caption").textContent = "Copied!";
  } catch {
    el("caption").textContent = latestCaption;
  }
});
