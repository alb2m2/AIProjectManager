# Episode 13 — Homepage Dashboard

## My Notes

The homepage is a custom HTML/CSS/JS single-page PWA that serves as the control panel for the house. It's the URL I open every morning. It shows weather, family calendar events, a stock ticker, service health status, storage usage, ZFS dataset breakdown, HA backup history, key contacts, and links to every service.

**Why custom HTML instead of a dashboard framework (Dashdot, Homarr, Organizr):**
I looked at all of them. None of them show exactly what I want in exactly the way I want it. Building it from scratch took a day, I understand every line of it, and I can change anything in 5 minutes. The constraint forced me to learn how the HA API, status-api, and NWS weather API actually work.

**The status-api (Flask):**
A Python Flask app running as a container at port 8081. It's the middleware between the homepage and all the data sources. Endpoints:
- `/status` — Docker container health (reads `/var/run/docker.sock`)
- `/weather` — NWS weather API (no API key needed, US-only)
- `/events` — CalDAV from Nextcloud (family calendar)
- `/stocks` — yfinance data
- `/location` — resolves DuckDNS for geolocation display
- `/storage` — ZFS status JSON + pool usage + HA backup list
- `/news` — optional RSS

The status-api runs with access to the host's Docker socket (`/var/run/docker.sock`) and a `/rootfs` mount of the host filesystem — so it can read ZFS status files that the cron job writes every 5 minutes.

**The ZFS status JSON file:**
A cron job runs `zfs-status-json.py` every 5 minutes and writes `/tmp/zfs-status.json`. The file contains pool state, snapshot counts per dataset, and per-dataset usage/compression stats. The homepage JavaScript reads this via the `/storage` endpoint and renders dataset bars.

**User permissions in the homepage:**
The homepage asks your name when you first open it (no authentication). Based on your name, it shows or hides sections — the admin portals and backup monitoring section are only visible to "Alberto." This isn't security — it's just noise reduction. The services themselves have their own authentication.

**Weather card:** 3-column layout: min/max temperatures + rain probability + NWS alerts. Below it: 7-day forecast. Uses NWS `points` API (no key) to get the forecast office, then fetches hourly and daily forecasts. US only.

**The `about` and `help` pages:** linked from the homepage. `about.html` explains the system to family members who want to understand what they're using. `help.html` has step-by-step guides for: syncing photos from iPhone/Android/Mac/PC, adding CalDAV to iOS/Android, etc.

---

## Twitter Thread

**Tweet 1 (hook):**
Every morning I open one URL.

Weather, family calendar, which services are running, how full my drives are, recent backups.

I built it myself in one day. Here's what I learned. 🧵

(Episode 14 of my home server series)

---

**Tweet 2:**
I tried every pre-built dashboard: Homarr, Dashdot, Organizr, Homer.

None of them showed exactly what I wanted. All of them had features I'd never use taking up space.

So I wrote it from scratch — plain HTML, CSS, and JavaScript. No framework.

Total size: 1 HTML file, ~1,200 lines. Loads instantly.

---

**Tweet 3:**
The homepage connects to a Flask API I wrote (status-api) that aggregates all the data.

```
/weather  → NWS forecast (no API key needed)
/events   → Nextcloud CalDAV (family calendar)
/status   → Docker container health
/storage  → ZFS pool usage + HA backups
/stocks   → stock ticker (yfinance)
```

One backend. Multiple data sources. The homepage just fetches and renders.

---

**Tweet 4:**
The weather card: no API key required.

The NWS (National Weather Service) API is free, no registration.

```javascript
// Step 1: get forecast office for your coordinates
const points = await fetch(
  'https://api.weather.gov/points/33.9,-84.3'
).then(r => r.json());

// Step 2: get the forecast
const forecast = await fetch(
  points.properties.forecast
).then(r => r.json());
```

3-column layout: min/max, rain probability, active alerts. Plus a 7-day strip below.

---

**Tweet 5:**
Service health: reads Docker's own API.

The status-api container has `/var/run/docker.sock` mounted. It asks Docker which containers are running and their health check status.

```python
import docker
client = docker.from_env()
containers = client.containers.list()
# name, status, health
```

Every service shows a green/red dot on the homepage. No external monitoring needed.

---

**Tweet 6:**
ZFS stats: a cron job + a JSON file.

Every 5 minutes, a Python script runs:
```bash
*/5 * * * * root python3 /usr/local/bin/zfs-status-json.py
```

It writes `/tmp/zfs-status.json` with pool state, snapshot counts, and per-dataset usage.

The status-api reads this file and serves it as JSON. The homepage renders progress bars per dataset.

---

**Tweet 7:**
HA backup monitoring: reads the backup directory.

```python
backup_dir = '/rootfs/mnt/data/backups'
files = glob.glob(backup_dir + '/*.tar')
# sort by mtime, return name + size + date
```

The status-api is mounted with a `/rootfs` view of the host filesystem so it can read files outside Docker.

The homepage shows the last 3 backups with dates and sizes. If backups stop, I notice immediately.

---

**Tweet 8:**
The calendar integration: CalDAV from Nextcloud.

```python
from caldav import DAVClient

client = DAVClient(
  url=NEXTCLOUD_CALDAV_URL,
  username=NC_USER,
  password=NC_PASS
)
# Fetch events for today in the correct timezone
```

The homepage shows today's events. HA also reads the same calendar — one source of truth for all displays in the house.

---

**Tweet 9:**
User-based section visibility.

The homepage asks your name once (stored in localStorage). Based on the name, some sections are hidden:

```javascript
function applyPermissions(name) {
  const adminSection = document.getElementById('admin-backups');
  if (adminSection) {
    adminSection.style.display = name === 'Alberto' ? '' : 'none';
  }
}
```

The backup monitoring, portal links, and ZFS details are only visible to me. Not security — just not cluttering everyone else's view.

---

**Tweet 10:**
Ticker: stocks + news in one scrolling bar at the top.

```javascript
// Fetch stocks and news separately
// Interleave: stock prices first, then news headlines
// Scroll continuously via requestAnimationFrame
```

One animation loop. Multiple content types. Family members see stock prices and current headlines without a separate widget.

---

**Tweet 11:**
Why I didn't use a framework.

React/Vue for a single HTML file is enormous overhead. The JavaScript I needed is 300 lines.

Key insight: `fetch()` + `setInterval()` covers 95% of what a dashboard needs. No state management. No virtual DOM. Just functions that call APIs and update the DOM.

The file loads in under 100ms. It works offline for cached data. It runs on any device.

---

**Tweet 12:**
The `help.html` page: the most underrated part.

Step-by-step guides for family members:
- How to sync photos from iPhone to Immich
- How to add the CalDAV calendar on Android
- How to connect to Vaultwarden from a new device
- How to use WireGuard when traveling

Accessible from the homepage. Written for people who aren't technical. Updated when something changes.

---

**Tweet 13:**
Next week: backups.

ZFS snapshots cover "I deleted this file 10 minutes ago." Restic + Backblaze B2 covers "my house burned down." Together they cover everything.

Follow for weekly posts on building a private home server from scratch. 👇

---

## LinkedIn Post

**Title:** I built my home server dashboard from scratch. Here's what I learned about the right level of abstraction.

I spent about an hour looking at pre-built home server dashboards before deciding to write my own.

Not because the existing options are bad — Homarr and Dashdot are genuinely well-made. But they were built around different assumptions than mine. They showed what their authors wanted to see. I wanted to see something specific, in a specific layout, pulling from data sources some of them don't support.

One day of work. One HTML file. Exactly what I wanted.

---

**What the dashboard shows**

The homepage is the URL I open every morning. It shows:

- Weather: today's min/max, rain probability, any NWS alerts, 7-day forecast
- Family calendar: today's events pulled from Nextcloud via CalDAV
- Stock ticker: a scrolling bar at the top with the prices I care about
- Service health: green/red dot per container — is everything running?
- Storage: ZFS pool usage and a bar per dataset (photos, music, media, backups)
- Backup history: the last 3 Home Assistant backups with dates and sizes
- Links: every service on the server, organized by who uses it

All of this loads from one HTML file in under 100ms.

---

**The middleware: a Flask API**

The homepage doesn't connect directly to every data source. Instead, it calls a single Flask API I wrote — the `status-api` — which aggregates everything and returns it as JSON.

This separation matters. If I change the NWS API request format, I fix it in the backend. The homepage code doesn't change. If I add a new data source, I add an endpoint to Flask. The frontend just fetches and renders.

The Flask app runs in a Docker container with two special mounts: `/var/run/docker.sock` (so it can query Docker's own API for container health) and a `/rootfs` view of the host filesystem (so it can read ZFS status files that a cron job writes every 5 minutes).

---

**ZFS monitoring without a monitoring service**

I don't run Prometheus or Grafana. I run a 40-line Python script as a cron job.

Every 5 minutes, the script runs `zfs` commands, parses the output, and writes a JSON file to `/tmp/zfs-status.json`. Pool state, snapshot counts, per-dataset usage, compression ratios — all in one file.

The status-api reads this file. The homepage calls the API endpoint. Per-dataset progress bars appear on the screen.

No monitoring stack. No dashboards-for-the-dashboard. A cron job, a JSON file, and a few `<div>` elements.

---

**The right level of abstraction**

This project made me think about when to reach for a framework and when to write plain code.

The decision point: how much of the framework do I actually need?

For a dashboard that fetches JSON from APIs and updates the DOM: `fetch()` and `setInterval()` cover everything. The JavaScript is 300 lines. React would add 40MB of dependencies to do the same thing.

For a production app with complex state, server-side rendering, and a team of developers: a framework is right. For a single-page dashboard running in my house: it's overhead.

The result loads faster, has zero dependencies, and is readable by anyone who knows basic JavaScript. I can open the file and understand every line without installing anything.

---

**Documentation for non-technical users**

The homepage links to a `help.html` page I wrote for family members.

Step-by-step guides: how to sync photos from iPhone to Immich, how to add the family calendar to Android, how to use WireGuard when traveling, what to do if something doesn't work.

Written for people who are not technical. Updated when something changes. Accessible from the homepage without needing to know what a server is.

This is the part of home server setups that technical guides consistently skip. The server isn't just for you — it's for your household. If your family can't use it without asking you, you haven't finished the project.

---

Next week: backups. ZFS snapshots handle "I deleted something by accident." Offsite backups handle "the house burned down." Together, they cover every scenario.

What's the one piece of information you'd want to see first thing every morning about your home?

---

## Visuals Needed

1. **Homepage screenshot** — the actual dashboard (sanitized: blur personal data, keep layout visible)
2. **Architecture diagram** — homepage → status-api → (Docker socket, ZFS JSON, Nextcloud CalDAV, NWS API, yfinance)
3. **Code card** — the fetchStorage() + ZFS dataset rendering JavaScript snippet
4. **help.html screenshot** — the family guide page showing the step-by-step format
