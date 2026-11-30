# Publish MailPeek 0.1.0

Run from the project root. For a fresh GitHub repository, use these commands
with an authenticated `gh` session.

```sh
git init -b main
git add .
git commit -m "Release MailPeek 0.1.0"
gh repo create mailpeek --public --source=. --push
```

If a GitHub repo already exists, clone it first and copy the project files
into that checkout. Review `git diff`, commit any changes and use
`git push origin main` to preserve history.

```sh
gh repo edit itspsr/mailpeek \
  --description "Self-hosted, privacy-friendly email open and click tracker. FastAPI + SQLite. Gmail extension included." \
  --enable-discussions
gh repo edit itspsr/mailpeek \
  --add-topic email-tracking --add-topic email-tracker --add-topic open-source \
  --add-topic fastapi --add-topic python --add-topic self-hosted \
  --add-topic tracking-pixel --add-topic gmail --add-topic chrome-extension \
  --add-topic sqlite --add-topic docker --add-topic privacy --add-topic analytics \
  --add-topic read-receipts --add-topic email-analytics --add-topic mailtrack-alternative
```

Verify CI, then configure a PyPI pending Trusted Publisher with project
`mailpeek-tracker`, owner `itspsr`, repo `mailpeek`, filename `pypi.yml`, and
environment `pypi`. If the name is already registered, you need publishing
rights or a new distribution name. Keep the CLI command `mailpeek` and update
the project metadata and install docs if renaming the distribution.
Create the GitHub environment before publication.

```sh
gh api --method PUT repos/itspsr/mailpeek/environments/pypi
gh run list -R itspsr/mailpeek --workflow ci.yml --branch main
gh release create v0.1.0 -R itspsr/mailpeek --target main --generate-notes
gh run list -R itspsr/mailpeek --workflow docker.yml
gh workflow run pypi.yml -R itspsr/mailpeek -f tag=v0.1.0
gh run list -R itspsr/mailpeek --workflow pypi.yml
```

In GitHub Packages, set the GHCR package visibility to Public after its first
publish. Verify anonymous `docker pull ghcr.io/itspsr/mailpeek:0.1.0` and
check `python -m pip index versions mailpeek-tracker`. Run the PyPI workflow only once the Trusted Publisher is configured. Docker Hub is optional. If you own the
matching Docker Hub repository, mirror the multi-arch image with
`docker buildx imagetools create -t itspsr/mailpeek:0.1.0 ghcr.io/itspsr/mailpeek:0.1.0`
after `docker login`. This activates the Docker Hub pulls badge.

Convert the banner to a 1280 × 640 PNG, then upload it under repository
**Settings → General → Social preview**.

```sh
inkscape docs/banner.svg --export-filename=/tmp/mailpeek-social-preview.png --export-width=1280 --export-height=640
```

## Good first issues

```sh
gh label create 'good first issue' -R itspsr/mailpeek --color 7057ff --force
gh issue create -R itspsr/mailpeek -l 'good first issue' -t 'Show local times in the event timeline' -b 'Render the UTC timestamp in the browser time zone and retain UTC in a title attribute. Verify daylight-saving and no-JavaScript behavior.'
gh issue create -R itspsr/mailpeek -l 'Add an image-blocking troubleshooting guide' -b 'Document testing with images blocked and loaded on two email clients. Use synthetic recipients and include expected dashboard behavior.'
gh issue create -R itspsr/mailpeek -l 'Add a webhook payload example' -b 'Document the open-event JSON schema and add a local receiver example. Demonstrate that recipients and IP addresses are absent.'
gh issue create -R itspsr/mailpeek -l 'Add empty-state copy for dashboard charts' -b 'Show an accessible text state when the page contains no events. Verify the populated chart remains visible when events exist.'
gh issue create -R itspsr/mailpeek -l 'Add an Android browser QA checklist' -b 'Document how to test sign-in, pixel creation, copy and timeline on two mobile browsers. Include viewport widths and expected behavior.'
```

## Launch checklist

- [ ] Verify the tagged release, public package links, successful CI, and HTTPS deployment.
- [ ] Smoke-test seeded data, open pixel, redirect and mobile dashboard. Verify Gmail delivery with a consenting test recipient.
- [ ] Post the following drafts once the source is public. Check each community's current rules.

### X

I built MailPeek, an MIT-licensed email open and click tracker you can run yourself. FastAPI, SQLite, a mobile dashboard, and IP storage off by default. Open events are signals, and the dashboard flags likely proxies. https://github.com/itspsr/mailpeek #OpenSource #SelfHosted

### LinkedIn

I built MailPeek to see how much email engagement data a small self-hosted app can collect while keeping the limitations visible. It tracks image requests and link redirects, flags possible automation, and exports raw events to CSV. The project includes a desktop Gmail extension and a dashboard that works on mobile. I'd welcome feedback on proxy detection and the self-hosting setup. https://github.com/itspsr/mailpeek

### Reddit r/selfhosted

**MailPeek — MIT-licensed email open/click tracking with SQLite**

I built a small FastAPI app for people who want email analytics on their own server. It has a Docker Compose setup, SQLite by default, optional PostgreSQL, CSV exports and a Gmail compose extension. The default leaves IPs out of the database and flags recognizable proxy user agents. Image caching and scanning can skew counts, so the timeline shows the raw signals. I'm interested in feedback on backup, retention and the setup docs. https://github.com/itspsr/mailpeek

### Hacker News

**Show HN: MailPeek, a self-hosted email open and click tracker**

I built MailPeek to put open-pixel requests and link redirects in a small, inspectable event timeline. It's an MIT-licensed FastAPI app with SQLite storage and runs directly or in Docker. The docs explain how proxy fetching, caching and scanners affect the counts. I'd like feedback on how to make those signals clearer. https://github.com/itspsr/mailpeek
