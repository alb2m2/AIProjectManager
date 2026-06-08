# Episode 10 — Vaultwarden

## My Notes

Vaultwarden is a lightweight, open-source reimplementation of the Bitwarden server. The client apps (browser extensions, iOS app, Android app, desktop app) are official Bitwarden — they just connect to my server instead of Bitwarden's cloud. From the app's perspective, there's no difference.

**Why HTTPS is non-negotiable:**
Vaultwarden without SSL is useless. The browser extension refuses to create accounts on HTTP. The iOS app refuses to connect. This isn't configurable — Bitwarden bakes it in as a security requirement. SSL must come first. I learned this the hard way by setting up Vaultwarden, opening the app, and getting nowhere until I had the cert.

**The ZeroSSL cert for DuckDNS:**
My cert is for `casamatamoros.duckdns.org`. Vaultwarden is on port 443 (standard HTTPS). This is the one service that gets the "nice" URL — no port number. `https://casamatamoros.duckdns.org` → Vaultwarden.

**SMTP for invites:**
I configured Vaultwarden with SMTP so it can send invite emails to family members. Without SMTP, invites don't work and the only way to add users is to create accounts directly in the admin panel. The SMTP is through Hostinger (my email host for cobblights.pro): port 587, STARTTLS.

**Service ownership:**
The Vaultwarden admin panel (`/admin`) stays with me. Clients (and family) get regular user accounts via invite. They never need the admin panel. They don't know it exists. This is a hard rule — admin panels are Alberto's domain.

**WebSocket (notifications/hub):**
The nginx `location /notifications/hub` block is what enables real-time sync between browser tabs and devices. Without it, adding a password on your phone doesn't immediately appear on the browser extension — it only syncs on the next manual refresh.

**What I store in Vaultwarden:**
All server credentials, API tokens, and service passwords. The `.tokens.db` SQLite file on the server contains the same critical passwords for use by automation scripts — but Vaultwarden is the human-facing store. Every new credential goes into both.

---

## Twitter Thread

**Tweet 1 (hook):**
I use 1Password. Except it runs on my server.

No subscription. No company storing my passwords. No "we were acquired" email.

Here's how to run your own password manager — compatible with every Bitwarden app. 🧵

(Episode 11 of my home server series)

---

**Tweet 2:**
Vaultwarden is an open-source Bitwarden server.

The Bitwarden apps — browser extension, iOS, Android, desktop — all connect to it natively. You just change the server URL in the app settings.

From the app's perspective: it's Bitwarden. Just running on your hardware.

---

**Tweet 3:**
The single hard requirement: HTTPS.

This is not optional and not configurable. I learned this the hard way.

I set up Vaultwarden, opened the browser extension, and got nowhere. No helpful error message — the app just wouldn't let me create an account. The iOS app refused to connect entirely. 

The answer: no SSL. The Bitwarden apps bake this in as a security requirement. You can't change it.

Set up nginx + SSL cert first. Then launch Vaultwarden. This order matters.

---

**Tweet 4:**
docker-compose:

```yaml
vaultwarden:
  image: vaultwarden/server:latest
  volumes:
    - ./vaultwarden:/data
  environment:
    - DOMAIN=https://[DUCKDNS_DOMAIN]
    - SMTP_HOST=smtp.hostinger.com
    - SMTP_PORT=587
    - SMTP_SECURITY=starttls
    - SMTP_FROM=alberto@cobblights.pro
    - SMTP_USERNAME=alberto@cobblights.pro
    - SMTP_PASSWORD=${VW_SMTP_PASSWORD}
    - ADMIN_TOKEN=${VW_ADMIN_TOKEN}
```

The `DOMAIN` variable is critical — it controls the base URL for invite email links.

---

**Tweet 5:**
nginx routes port 443 to Vaultwarden:

```nginx
server {
  listen 443 ssl;
  server_name [DUCKDNS_DOMAIN];

  location / {
    set $upstream vaultwarden;
    proxy_pass http://$upstream:80;
  }

  location /notifications/hub {
    set $upstream vaultwarden;
    proxy_pass http://$upstream:80;
    proxy_http_version 1.1;
    proxy_set_header Upgrade $http_upgrade;
    proxy_set_header Connection "upgrade";
  }
}
```

The `/notifications/hub` block enables real-time sync between devices.

---

**Tweet 6:**
Adding family members:

1. Go to `https://[DUCKDNS_DOMAIN]/admin`
2. Users → Invite User → enter their email
3. They receive an email, click the link, create their password

They're now on your Vaultwarden. Same app they'd use for a paid plan. Their passwords stay on your server.

---

**Tweet 7:**
Connecting the Bitwarden app:

iOS: Settings → (your email) → Self-hosted → Server URL: `https://[DUCKDNS_DOMAIN]`

Browser extension: Settings icon → Self-hosted Environment → Server URL: same.

Log in with your email and password. Everything syncs.

---

**Tweet 8:**
The data is a SQLite database at `vaultwarden/db.sqlite3`.

Small, fast, reliable for this use case. No need for PostgreSQL here — Vaultwarden is one user's password manager, not a high-concurrency app.

Back it up with everything else on the SSD. Keep it in your Restic offsite backup.

---

**Tweet 9:**
The admin panel is yours alone.

`https://[DUCKDNS_DOMAIN]/admin` — gated by the `ADMIN_TOKEN`.

Family members never need it. They have regular user accounts. They don't know the admin URL exists.

Hard rule: admin panels stay with the server owner. Always.

---

**Tweet 10:**
Emergency access is a Vaultwarden feature worth setting up.

You designate a trusted person. They can request access to your vault. You have a window to deny it. If you don't (or can't), they get access after the window expires.

For a home setup: set up emergency access for a family member. It's the "what happens if something happens to me" answer.

---

**Tweet 11:**
The difference vs. a paid Bitwarden subscription:

| | Vaultwarden | Bitwarden paid |
|---|---|---|
| Cost | $0/month | $3–5/month |
| Your data location | Your server | Bitwarden's cloud |
| Offline access | ✅ (local vault) | ✅ (cached) |
| App compatibility | Full | Full |
| Audit/compliance | DIY | Third-party audited |

---

**Tweet 12:**
One thing to remember: availability.

Bitwarden's cloud is up 99.9%+ of the time.
Your server is up as long as you keep it running.

The Bitwarden apps cache your vault locally. If your server is down, you can still read your passwords. You just can't add new ones until it's back up.

For a home setup: acceptable. For a business: think carefully.

---

**Tweet 13:**
Next week: Immich.

Google Photos, self-hosted — with facial recognition, map view, and automatic backups from every phone in the family.

Follow for weekly posts on building a private home server from scratch. 👇

---

## LinkedIn Post

**Title:** I run my own password manager. Here's why — and the one thing that has to be true before it works at all.

I've used every major password manager. LastPass, 1Password, Bitwarden. They work well. They're also subscription services storing your most sensitive data on their servers.

LastPass had a major breach in 2022. 1Password was acquired by a private equity firm in 2019. Bitwarden remains independent and open-source — and they're the reason my self-hosted setup works.

---

**What Vaultwarden is**

Vaultwarden is an open-source reimplementation of the Bitwarden server API. It's designed to be lightweight — it runs on modest hardware, stores everything in a SQLite database, and is compatible with all official Bitwarden client apps.

The browser extension, iOS app, Android app, and desktop app are official Bitwarden. They just connect to a different server URL. From the app's perspective, there's nothing unusual. The UI is identical. The sync behavior is identical. The only difference is where your data lives.

---

**The one hard requirement: HTTPS**

This is not configurable and is not something you work around.

The Bitwarden browser extension checks whether it's connecting over HTTPS before allowing any account creation or login. The iOS app refuses to connect to an HTTP endpoint. This is a security decision baked into the client apps — they won't send your passwords over an unencrypted connection.

This means setting up SSL must happen before setting up Vaultwarden. If you've followed this series from the beginning and nginx with a ZeroSSL certificate is already running, you're ready. If not, that's the prerequisite.

I learned this by setting up Vaultwarden, opening the app, and spending an hour wondering why nothing worked. The answer was: no HTTPS, no Bitwarden. Full stop.

---

**SMTP for invite emails**

Vaultwarden can email invites to family members. Someone gets an email, clicks the link, creates their account. Clean experience.

This requires configuring an SMTP server. I use the same one I use for my business email — Hostinger's SMTP, port 587, STARTTLS. The configuration goes in the docker-compose environment variables.

Without SMTP, the only way to add users is to create accounts directly in the admin panel and manually share the credentials. Workable but not elegant. Set up SMTP first.

---

**Service ownership**

The Vaultwarden admin panel lives at `/admin`. It's protected by an admin token I set.

Family members don't need it, don't have access to it, and don't know it exists. They have regular user accounts created via invite. They manage their own passwords in the app like any user would.

This is a general principle I apply to every service on the server: admin panels stay with me. Clients and family members get user-level accounts with exactly the permissions they need. Separation between "user" and "admin" is enforced from day one.

---

**Real-time sync**

The nginx configuration for Vaultwarden includes a special location block for `/notifications/hub`. This endpoint handles WebSocket connections that enable real-time vault sync.

Without it: if you add a password on your phone, the browser extension won't see it until you manually trigger a sync. With it: changes propagate across all your devices in seconds.

This is easy to miss when first setting up the nginx config. The main proxy_pass works without the WebSocket block — so everything appears to work until you notice the sync latency.

---

**The availability tradeoff**

Bitwarden's cloud service has commercial uptime guarantees. My home server is up as long as I keep it running.

The practical impact is smaller than it sounds. Bitwarden client apps cache your vault locally. If the server is down, you can still read every password you already have. You just can't add new ones until the server is back up.

For a home setup, this is an acceptable tradeoff. My server has been down for maintenance a handful of times — minutes, not hours. I've never been locked out of a password I needed.

For a business with strict availability requirements: this tradeoff deserves careful thought. A home server is not infrastructure.

---

Next week: Immich. Google Photos for your home server — facial recognition, map view, automatic backup from every device in the family.

What would make you consider moving from a commercial password manager to a self-hosted one?

---

## Visuals Needed

1. **Architecture diagram** — Bitwarden app → HTTPS → nginx → Vaultwarden container → SQLite
2. **App setup screenshot** — iOS Bitwarden showing the "Self-hosted" server URL field (sanitized)
3. **Invite flow diagram** — admin panel → invite → email → user creates account → syncs
4. **Availability comparison** — chart: Bitwarden cloud vs. self-hosted, what works offline vs. not
