"use strict";
const form = document.querySelector("form");
const status = document.querySelector("[role=status]");
chrome.storage.local.get("origin").then(({origin}) => {
  if (origin) form.elements.origin.value = origin;
});
form.addEventListener("submit", async event => {
  event.preventDefault();
  try {
    const url = new URL(form.elements.origin.value);
    const loopback = ["localhost", "127.0.0.1"].includes(url.hostname);
    if ((url.protocol !== "https:" && !(loopback && url.protocol === "http:")) ||
        url.username || url.password || url.pathname !== "/" || url.search || url.hash) {
      throw new Error("Enter an HTTPS origin or a local HTTP origin.");
    }
    const pattern = url.protocol + "//" + url.hostname + "/*";
    if (!await chrome.permissions.request({origins: [pattern]})) {
      throw new Error("Server permission was declined.");
    }
    const previous = await chrome.storage.local.get("pattern");
    await chrome.storage.local.set({origin: url.origin, token: form.elements.token.value, pattern});
    if (previous.pattern && previous.pattern !== pattern) {
      await chrome.permissions.remove({origins: [previous.pattern]});
    }
    form.elements.token.value = "";
    status.textContent = "Saved. Open a Gmail compose window.";
  } catch (error) {
    status.textContent = error.message;
  }
});
