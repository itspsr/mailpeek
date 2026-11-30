# Privacy

MailPeek stores labels, subjects, recipient addresses, destination URLs,
event timestamps and user agents. The release disables Uvicorn access logs and
leaves the event IP field empty by default. Rate limiting uses the peer address
in process memory. Proxies, CDNs and hosting providers may keep their own
access logs. Configure those independently and review them before deployment.

Set STORE_IP=true only when you have a clear reason and suitable disclosure.
It records the immediate network peer, which may be a proxy, and it applies to
new events only. Disabling it does not erase existing records or backups.

Disclose image and click tracking to recipients where applicable, handle
consent and other applicable obligations, and set a retention schedule.
Restrict access to the database and CSV exports. An operator can remove a
recipient's events, links and email rows in that order in one transaction,
then apply their retention policy to exports and backups. Disabling
notifications limits sharing with third parties. When configured, Telegram and
the webhook receive an opaque email ID and an automation flag.

Open counts can include image prefetching and click counts can include link
scanners. MailPeek does not read inbox contents or verify that a human read
an email. See [Apple's Mail Privacy Protection guide](https://support.apple.com/guide/iphone/iphf084865c7/ios).
