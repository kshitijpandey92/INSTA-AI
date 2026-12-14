/**
 * InstaNotify Gmail notification endpoint.
 * Configure Script Properties:
 * NOTIFY_TOKEN = same secret configured in Cloudflare
 * NOTIFY_TO = kshitijpandey92@gmail.com
 */
function doPost(e) {
  try {
    var body = JSON.parse((e.postData && e.postData.contents) || "{}");
    var props = PropertiesService.getScriptProperties();
    var expected = props.getProperty("NOTIFY_TOKEN");
    var recipient = props.getProperty("NOTIFY_TO") || "kshitijpandey92@gmail.com";
    if (!expected || body.token !== expected) {
      return ContentService.createTextOutput("Unauthorized");
    }
    var eventId = String(body.eventId || "").slice(0, 80);
    var occurredAt = String(body.occurredAt || "").slice(0, 50);
    MailApp.sendEmail({
      to: recipient,
      subject: "InstaNotify: Instagram link clicked",
      body: "Someone clicked the Instagram redirect link.\n\nTime (UTC): " +
        occurredAt + "\nEvent ID: " + eventId +
        "\n\nNo Instagram account credentials, cookies, or session data were collected."
    });
    return ContentService.createTextOutput("OK");
  } catch (err) {
    return ContentService.createTextOutput("Error");
  }
}
