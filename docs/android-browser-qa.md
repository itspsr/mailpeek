# Android browser QA checklist

Use this checklist before a release that touches the dashboard, forms, tables, or the copy buttons. Test on a physical Android device in Chrome and Firefox; desktop device emulation does not cover soft-keyboard resizing or Android clipboard behavior.

## Test setup

- Use a reachable HTTPS origin, or `http://localhost:8000` through Termux. Clipboard access needs a secure context; on a plain-HTTP LAN address, expect the copy button to select the field and say **Selected** instead of **Copied**.
- Start with `mailpeek seed-demo` so the dashboard has a few emails and events.
- Test these viewports, in portrait and landscape:
  - 360 × 800 CSS px (small phone)
  - 412 × 915 CSS px (large phone)
  - 800 × 1280 CSS px (tablet / desktop layout)
- In both browsers, open DevTools remote debugging if available and confirm `window.innerWidth` matches the target width. Android system bars and browser toolbars reduce the usable height, not the width.

## Sign-in

| Check | Expected |
| --- | --- |
| Page loads at 360 px wide | Card fits without horizontal scrolling; password field and **Sign in** button are visible |
| Soft keyboard opens on the password field | Submit button remains reachable by scrolling; no field is clipped behind the keyboard |
| Wrong password | Error appears in the card with `role="alert"`; form remains usable |
| Correct password | Redirects to `/` and the nav shows **Export CSV** and **Sign out** |

## Create a tracking pixel

1. At 360 px and 412 px, fill **Label**, **Recipient**, and **Subject**.
2. Tap **Create pixel** and watch the button while the request runs.
3. Confirm the result block appears with the generated pixel HTML.
4. Tap **Copy HTML** and paste into a scratch note.
5. Tap **View email**.

Expected:

- The two-column `.columns` grid collapses to one column at or below 670 px.
- The button is disabled during the request and re-enabled afterwards.
- Invalid recipient or empty required field shows an inline error, not a browser alert.
- Copy reports **Copied** on HTTPS/localhost. On insecure HTTP it selects the textarea and reports **Selected**.
- **View email** opens `/emails/<uuid>`.

## Email detail and timeline

| Check | Expected |
| --- | --- |
| Detail page at 360 px | Tracking-pixel and tracked-link cards stack vertically |
| Pixel textarea | Read-only and scrolls inside its box; it must not widen the page |
| Create tracked link | Result input appears; **Copy link** copies or selects the URL |
| Timeline table | Scrolls inside `.table-scroll`; page itself does not scroll sideways |
| Rotate to landscape | Cards remain usable; table still scrolls within its container |
| Long user-agent string | Wraps inside the cell instead of forcing the table wider than the viewport |

## Dashboard table and pagination

- At 360/412 px, the **Emails** table scrolls horizontally inside its container; the header and body stay aligned.
- With more than one page, **Next** and **Previous** are visible without zooming.
- With no emails, the table shows **Create a tracked email to get started.**
- On a tablet width (800 px), the dashboard returns to two columns and the table uses the available width.

## Browser-specific checks

**Chrome for Android**

- Test the soft keyboard covering the submit button on the login and create-pixel forms.
- Confirm the clipboard path works on HTTPS and falls back to selection on HTTP.
- Rotate the device while the generated-pixel block is open; the textarea keeps its value.

**Firefox for Android**

- Repeat the same flows at 360 px and 412 px.
- Confirm the table scroll container does not trap vertical page scrolling.
- Confirm the copy fallback selects the textarea when clipboard access is denied.

## Out of scope

- The Gmail extension is desktop Chrome only and is not expected to load in Gmail for Android.
- Pixel opens from mobile mail clients are not part of this UI checklist; use the pixel URL and `curl` instructions in the main README to test tracking separately.
