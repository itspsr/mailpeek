<div align="center">
  <img src="docs/banner.svg" width="960" alt="MailPeek, self-hosted email analytics">
  <p><img src="docs/logo.svg" width="48" alt="MailPeek logo"></p>
</div>

[![MIT license](https://img.shields.io/github/license/itspsr/mailpeek)](LICENSE)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue)](https://www.python.org/)
[![CI](https://img.shields.io/github/actions/workflow/status/itspsr/mailpeek/ci.yml?branch=main)](https://github.com/itspsr/mailpeek/actions/workflows/ci.yml)
[![Stars](https://img.shields.io/github/stars/itspsr/mailpeek)](https://github.com/itspsr/mailpeek/stargazers)
[![Last commit](https://img.shields.io/github/last-commit/itspsr/mailpeek)](https://github.com/itspsr/mailpeek/commits/main)
[![PRs welcome](https://img.shields.io/badge/PRs-welcome-brightgreen)](CONTRIBUTING.md)
[![Docker pulls](https://img.shields.io/docker/pulls/itspsr/mailpeek?label=Docker%20Hub%20pulls)](https://hub.docker.com/r/itspsr/mailpeek)

**MailPeek is a self-hosted email open tracker and Mailtrack alternative for tracking image loads and link clicks from your own server.** Use it when you want an email tracking signal similar to a read receipt, with the raw events available for review.

- 📨 Paste a tracking pixel into HTML email or insert it using the desktop Gmail extension.
- 📊 Search tracked emails, filter by status, and inspect open or click events in your local time.
- 🔒 Store analytics in SQLite or PostgreSQL. IP storage is off by default.
- 📦 Export CSV and optionally notify Telegram or a webhook.

## Live demo

[**Open the interactive MailPeek demo**](https://itspsr.github.io/mailpeek/)

Create a demo email, simulate an open and a click, filter the timeline, and export sample events as CSV. The browser keeps demo data locally. For a real tracking-pixel request and redirect, [run the full MailPeek app with demo data](docs/demo-guide.md).

![Interactive MailPeek demo showing creation, simulated activity, and filters](docs/mailpeek-demo.gif)

## Screenshots

| Desktop dashboard | Mobile dashboard |
| --- | --- |
| ![MailPeek desktop dashboard with synthetic email activity](docs/mailpeek-dashboard.png) | ![MailPeek mobile dashboard](docs/mailpeek-mobile.png) |

![MailPeek email detail and event timeline](docs/mailpeek-timeline.png)

![Walkthrough of dashboard search, status and timeline filters](docs/mailpeek-walkthrough.gif)

Captured from MailPeek using synthetic data.

## Deploy

[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy?repo=https%3A%2F%2Fgithub.com%2Fitspsr%2Fmailpeek)
[![Deploy on Railway](https://railway.com/button.svg)](https://railway.com/new)

Render's Blueprint defines a paid persistent disk. Set the admin password and your HTTPS origin. On Railway select **Deploy from GitHub Repo**, choose `itspsr/mailpeek`, attach a persistent volume at `/data` or supply PostgreSQL, set secrets, and generate a public domain. The Railway button opens the project builder and requires those setup steps. The Docker pulls badge starts reporting once a Docker Hub mirror exists. The container workflow publishes to GHCR.

## Quick start

### Install with pip

```sh
git clone https://github.com/itspsr/mailpeek.git
cd mailpeek
python3 -m venv .venv
. .venv/bin/activate
python -m pip install .
cp .env.example .env
python -c 'import secrets; print("ADMIN_PASSWORD="+secrets.token_urlsafe(18)); print("SESSION_SECRET="+secrets.token_urlsafe(32))' >> .env
mailpeek seed-demo
mailpeek serve
```

Open [localhost:8000](http://localhost:8000). Read `ADMIN_PASSWORD` from your local `.env` and sign in. After the PyPI release, install with `python -m pip install mailpeek-tracker==0.1.0` in an activated environment. Use `pip install '.[postgres]'` for PostgreSQL from source.

### Docker

Run this from the repository with the `.env` created above after the GHCR package is public.

```sh
docker run --rm --env-file .env -e DATABASE_URL=sqlite:////data/mailpeek.db -p 127.0.0.1:8000:8000 -v mailpeek-data:/data ghcr.io/itspsr/mailpeek:0.1.0
```

### Docker Compose

```sh
docker compose up --build -d
docker compose exec mailpeek mailpeek seed-demo
curl --fail http://localhost:8000/health
```

### Android and Termux

The dashboard works in Android or iOS browsers. Host it on a reachable HTTPS
server to view it from your phone and receive signals from outside your
network. Use the [Android browser QA checklist](docs/android-browser-qa.md) to verify changes in Chrome and Firefox.

To run a local SQLite demo on Android with a current Termux build:

```sh
pkg update
pkg install python git rust clang make pkg-config
git clone https://github.com/itspsr/mailpeek.git
cd mailpeek
python -m venv .venv
. .venv/bin/activate
python -m pip install .
cp .env.example .env
python -c 'import secrets; print("ADMIN_PASSWORD="+secrets.token_urlsafe(18)); print("SESSION_SECRET="+secrets.token_urlsafe(32))' >> .env
mailpeek seed-demo
mailpeek serve
```

Open `http://localhost:8000` on the phone. Building native dependencies can
take time on Android. The Termux demo uses a loopback address. Mail providers
need a public HTTPS origin to fetch pixels. The unpacked Gmail extension
requires desktop Chrome and does not run in the Gmail mobile app.

### Gmail extension

Set `EXTENSION_TOKEN` in `.env` to a random token from
`python -c 'import secrets; print(secrets.token_urlsafe(32))'`, then restart.
At `chrome://extensions` enable **Developer mode**, choose **Load unpacked**,
and select `extension/`. Open the toolbar icon, save the MailPeek origin and
token, and grant access to that host. In a new Gmail compose window, enter the
single To address into the MailPeek field and check **Track with MailPeek**.
The extension inserts the pixel into the compose body. Review the intended
recipient before sending and wait 10 seconds after creating the pixel before
testing receipt. If Gmail removes the image or changes its compose markup,
use a sender that accepts HTML source and paste the snippet from the dashboard.

## How the pixel works

```mermaid
sequenceDiagram
    participant Client as Mail client or proxy
    participant MP as MailPeek
    participant DB as Database
    Client->>MP: Request transparent PNG
    opt At least 10 seconds after creation
        MP->>DB: Save open with timestamp and proxy hint
    end
    MP-->>Client: Return PNG with no-cache headers
```

For a local test, create an email in the dashboard. Take the URL from its
pixel HTML and run the following. The first request made after ten seconds
should appear in the timeline with a possibly automated signal.

```sh
read -r -p 'Paste pixel URL: ' MAILPEEK_PIXEL_URL
sleep 11
curl --fail --user-agent GoogleImageProxy --dump-header - --output /tmp/mailpeek-pixel.png "$MAILPEEK_PIXEL_URL"
```

## Environment

| Variable | Behavior |
| --- | --- |
| `ADMIN_PASSWORD` | Required. Single admin credential, 12 or more characters. |
| `SESSION_SECRET` | Required. Cookie signing secret, 32 or more characters. Rotate to invalidate sessions. |
| `PUBLIC_URL` | External HTTP(S) origin. Defaults to `http://localhost:8000` or Railway's HTTPS domain. |
| `DATABASE_URL` | Defaults to `sqlite:///mailpeek.db` locally and `sqlite:////data/mailpeek.db` in the container. Supports PostgreSQL. |
| `MAILPEEK_DOCKER_DATABASE_URL` | Compose override for the container database. |
| `PORT` | Defaults to 8000, with CLI `--port` taking precedence. |
| `STORE_IP` | Defaults to false. True persists the immediate peer address for new events. |
| `CORS_ORIGINS` | Comma-separated allowed origins. Empty by default. |
| `EXTENSION_TOKEN` | Optional 32+ character bearer token for Gmail email creation. |
| `WEBHOOK_URL` | Optional endpoint for open-event JSON. |
| `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID` | Set both to enable optional open messages. |

## Known limitations

- Image blocking can hide opens. Apple Mail Privacy Protection can fetch images
  automatically, and webmail proxies may cache requests or conceal their
  origins. Link scanners can register clicks.
- Proxy labels are heuristics. Counts include flagged requests. Unique opens
  count the tracked copy's declared recipient once, so create one copy per
  recipient. A forwarded message shares the original recipient's tracking ID.
- The first 10 seconds are ignored, which can suppress a genuine early open.
  Sent is a dashboard status for a registered copy without any events.
- Tracking records contain recipient metadata and activity. Review applicable
  privacy obligations before deployment. See [Privacy](docs/privacy.md) for
  collection, retention and provider logging.

## Roadmap

- Event retention and deletion controls.
- User-agent confidence labels and chart date ranges.
- A broader test matrix for Gmail compose and Postgres.

## Contributing

Start with [CONTRIBUTING.md](CONTRIBUTING.md), the
[architecture](docs/architecture.md) and the [release guide](docs/release.md).

## License

[MIT](LICENSE).

## Star history

[![Star history chart](https://api.star-history.com/svg?repos=itspsr/mailpeek&type=Date)](https://www.star-history.com/#itspsr/mailpeek&Date)
