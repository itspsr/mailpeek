# Android browser QA

Run this checklist on physical Android devices in Chrome and Firefox before a
dashboard release. Use browser automation to check CSS widths and basic flows.
Use the device to check the soft keyboard, rotation, and Android clipboard.

## Prepare

1. Start a disposable instance and run `mailpeek seed-demo`. Use addresses under
   `example.org` in every test. Avoid taking screenshots of real tracking data.
2. Open the dashboard over HTTPS, or at `http://localhost:8000` in Termux. For
   the fallback check, use a separate disposable instance on plain HTTP on a
   trusted LAN with throwaway credentials.
3. Record the device, Android version, browser version, orientation, origin
   type, and CSS width (`window.innerWidth`).

| CSS viewport width | Expected dashboard and detail layout |
| --- | --- |
| 360 px and 412 px | Cards stack. Only tables may scroll horizontally. |
| 670 px | Cards still stack. |
| 671 px and 800 px | Two columns. The page itself still fits the viewport. |

## Check the flows

| Flow | Steps and expected result |
| --- | --- |
| Sign in | Try a wrong password and check the inline error. Sign in correctly and confirm **Export CSV** and **Sign out** appear. With the soft keyboard open, scroll to the submit button. |
| Create a pixel | Try a missing field and a malformed recipient. The browser should stop the invalid submission. Fill valid synthetic data and create the pixel. Confirm the result includes tracking HTML and **View email** opens its detail page. |
| Copy | Copy the pixel HTML or a tracked link over HTTPS or localhost and paste it into a scratch note. On an HTTP LAN origin or with clipboard access denied, the field is selected and the button says **Selected**. Copy manually and confirm the button returns to its normal label. |
| Search and status | Search by label, recipient, and subject with mixed case. Combine search with a status. Confirm **Clear** restores all rows and a search with no matches shows the filter empty state. |
| Pagination | Use a disposable database with more than 50 matching emails. Follow **Next** and **Previous** and confirm both filters stay applied. |
| Tracked link | Add a URL under `example.org`, copy the tracking URL, and open it. Confirm it redirects and a click appears after refreshing the timeline. |
| Timeline | Filter by **Opens**, **Clicks**, and **All events**. Check the displayed local time against the UTC value in the time element's tooltip or markup. Confirm the CSV still contains UTC. Rotate and check that wide tables scroll inside their cards. |
| Sign out | Sign out. Reopen the dashboard and confirm it asks for the password. |

## Record results

Mark each failed or skipped flow explicitly. Include CSS width, origin type,
reproduction steps, and a screenshot or short recording using synthetic data.
The Gmail extension needs desktop Chrome. Test remote email image loading
separately from this mobile dashboard checklist.

The checklist builds on [Abhishek Deepak's contribution in PR #6](https://github.com/itspsr/mailpeek/pull/6).
