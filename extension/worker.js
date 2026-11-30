"use strict";
chrome.storage.local.setAccessLevel({accessLevel: "TRUSTED_CONTEXTS"});

async function createPixel(message) {
  const {origin, token} = await chrome.storage.local.get(["origin", "token"]);
  if (!origin || !token) throw new Error("Set the server and token from the MailPeek toolbar icon.");
  const response = await fetch(origin + "/api/emails", {
    method: "POST",
    credentials: "omit",
    redirect: "error",
    signal: AbortSignal.timeout(10000),
    headers: {"Content-Type": "application/json", Authorization: "Bearer " + token},
    body: JSON.stringify({label: message.subject, subject: message.subject, recipient: message.recipient}),
  });
  if (!response.ok) throw new Error("MailPeek returned HTTP " + response.status + ".");
  const {pixel_url} = await response.json();
  const pixel = new URL(pixel_url);
  if (pixel.origin !== origin || !/^\/track\/open\/[\da-f-]{36}\.png$/.test(pixel.pathname)) {
    throw new Error("MailPeek returned an invalid pixel URL.");
  }
  return {pixel: pixel.href};
}

chrome.runtime.onMessage.addListener((message, sender, sendResponse) => {
  if (message.type !== "createPixel" || !sender.url?.startsWith("https://mail.google.com/")) return;
  createPixel(message).then(sendResponse, error => sendResponse({error: error.message}));
  return true;
});
