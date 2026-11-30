"use strict";
const installed = new WeakSet();

function findCompose() {
  for (const subject of document.querySelectorAll('input[name="subjectbox"]')) {
    const compose = subject.closest('[role="dialog"]') || subject.closest("form");
    const body = compose?.querySelector('[contenteditable="true"][role="textbox"][aria-multiline="true"]');
    if (!body || installed.has(subject)) continue;
    installed.add(subject);
    const toolbar = document.createElement("div");
    const toggle = document.createElement("label");
    const checkbox = document.createElement("input");
    checkbox.type = "checkbox";
    toggle.append(checkbox, " Track with MailPeek");
    const status = document.createElement("span");
    status.setAttribute("role", "status");
    const recipient = document.createElement("input");
    recipient.type = "email";
    recipient.placeholder = "Single To address";
    recipient.setAttribute("aria-label", "Tracking recipient");
    recipient.maxLength = 254;
    recipient.style.marginInline = "8px";
    toolbar.append(toggle, recipient, status);
    body.before(toolbar);
    checkbox.addEventListener("change", async () => {
      const previous = body.querySelector("img[data-mailpeek]");
      if (!checkbox.checked) {
        previous?.remove();
        status.textContent = "Pixel removed.";
        return;
      }
      const address = recipient.value.trim();
      const title = subject.value.trim() || "(No subject)";
      if (!address || !recipient.checkValidity() || title.length > 120) {
        checkbox.checked = false;
        status.textContent = "Enter the single To address and a subject of up to 120 characters.";
        return;
      }
      checkbox.disabled = true;
      status.textContent = "Creating pixel…";
      try {
        const result = await chrome.runtime.sendMessage({type: "createPixel", recipient: address, subject: title});
        if (result.error) throw new Error(result.error);
        if (!body.isConnected) return;
        const pixel = document.createElement("img");
        pixel.dataset.mailpeek = "true";
        pixel.width = pixel.height = 1;
        pixel.alt = "";
        pixel.src = result.pixel;
        body.append(pixel);
        body.dispatchEvent(new Event("input", {bubbles: true}));
        status.textContent = "Pixel inserted. Confirm the To address before sending.";
      } catch (error) {
        checkbox.checked = false;
        status.textContent = error.message;
      } finally {
        checkbox.disabled = false;
      }
    });
  }
}

let pending = false;
new MutationObserver(() => {
  if (pending) return;
  pending = true;
  requestAnimationFrame(() => {
    pending = false;
    findCompose();
  });
}).observe(document.body, {childList: true, subtree: true});
findCompose();
