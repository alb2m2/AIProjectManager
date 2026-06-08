# Episode 15 — How It All Connects

## My Notes

This is the finale — the full picture. Every episode covered one layer. This one shows how they relate.

**The mental model that unifies everything:**
There are four stacking layers:
1. **Hardware** — the physical substrate (CPU, RAM, SSD, ZFS mirror)
2. **OS + orchestration** — Ubuntu Server + Docker (the platform everything runs on)
3. **Infrastructure services** — AdGuard, WireGuard, nginx (the invisible networking layer)
4. **Application services** — HA, Nextcloud, Vaultwarden, Immich, etc. (what users actually touch)

Within layer 3, the services have a specific dependency order: AdGuard must be running before WireGuard (DNS), nginx must be running before any HTTPS service is reachable. Within layer 4, HA depends on Nextcloud (CalDAV), MA depends on Navidrome (Subsonic), and the homepage depends on status-api (data aggregation).

**The three things I'd do differently:**

1. **Start with ZFS from day one, not as an upgrade.** I migrated data from SSD to ZFS mid-stream. That's extra work and risk. In a new setup: install the OS, create the ZFS pool, never put data anywhere else.

2. **Run nginx with the Docker DNS resolver from the first day.** The cached IP bug (ep07) bit me multiple times during the setup. It's a one-time configuration change that eliminates an entire class of 502 errors. Now it's in the template.

3. **Set a static IP for every Docker container that's referenced by IP elsewhere.** Docker assigns IPs dynamically. The nginx resolver workaround handles it at the proxy level, but services that reference each other by IP (HA → Nextcloud CalDAV using the host IP) are more robust if the host IP is truly static (which it is — but the Docker bridge gateway can theoretically change if you recreate the bridge).

**The dependency map:**
```
AdGuard → resolves local domains
  └── enables: WireGuard (remote DNS), all HTTPS services (split-horizon)

WireGuard → encrypted remote access
  └── uses: AdGuard DNS (DNS inside tunnel)

nginx → HTTPS termination
  └── routes to: Vaultwarden, Immich, Nextcloud

Home Assistant → automation platform
  └── reads: Nextcloud CalDAV (events)
  └── controls: lights, speakers, thermostat
  └── connects to: Music Assistant (native integration)

Music Assistant → multi-room audio
  └── sources: Navidrome (local), YT Music, TuneIn, Radio Browser
  └── targets: Sonos, SHIELD, TVs

Homepage → control panel
  └── data from: status-api
     └── reads: Docker socket, ZFS JSON, Nextcloud CalDAV, NWS, yfinance

ZFS → storage for all bulk data
  └── datasets: photos, music, media, nextcloud, backups
  └── snapshots: auto, every 15min–monthly
```

**What's still pending:**
- Restic + Backblaze B2 (offsite backup)
- Samba (family shared drive)
- Jellyfin GPU transcoding
- Ecobee recovery from RPi

**Cost summary (monthly):**
- Electricity: ~$3.50/month ($42/year)
- Backblaze B2: ~$1.20/month (once Restic is set up)
- DuckDNS: free
- ZeroSSL: free
- All software: free/open source

Total: ~$5/month after hardware is paid off.

**What it replaced:**
- Google Photos: $3–10/month
- Google Drive 2TB: $10/month
- Spotify: $10/month
- Netflix: $16/month
- 1Password: $3/month
Total: ~$42–49/month = $504–588/year

Payback period on hardware (~$450): under a year.

---

## Twitter Thread

**Tweet 1 (hook):**
16 weeks ago I started explaining my home server.

Today: the full picture — how every layer connects, what I'd do differently, and the real cost breakdown.

Thread finale. 🧵

(Episode 16 of my home server series)

---

**Tweet 2:**
The four layers of the stack:

```
Layer 4: Applications (what users touch)
├── Home Assistant, Nextcloud, Vaultwarden
├── Immich, Jellyfin, Navidrome
└── Homepage dashboard

Layer 3: Infrastructure (invisible)
├── AdGuard (DNS)
├── WireGuard (VPN)
└── nginx (HTTPS)

Layer 2: Orchestration
└── Docker + docker-compose

Layer 1: Hardware + OS
└── Ubuntu Server + ZFS mirror
```

Each layer depends on the one below. None works without its foundation.

---

**Tweet 3:**
The dependency map that matters:

AdGuard must be up before WireGuard (remote clients need DNS).
nginx must be up before any HTTPS service is usable.
Nextcloud must be up before HA reads calendar events.
Navidrome must be up before Music Assistant streams music.

`docker-compose` handles startup order via `depends_on`. The whole stack comes up correctly with one command.

---

**Tweet 4:**
A data request from the living room TV:

1. TV asks AdGuard: "what's `casamatamoros.duckdns.org`?"
2. AdGuard answers: `192.168.1.200` (local DNS rewrite)
3. TV connects to nginx on port 443 or 4433 or 8443
4. nginx terminates TLS, forwards to the right container
5. Container responds
6. nginx sends encrypted response back to TV

Every service in this series participates in that chain.

---

**Tweet 5:**
What I'd do differently — #1: ZFS from day one.

I migrated data mid-stream: SSD → ZFS. Extra work, unnecessary risk.

New rule: install the OS, create the ZFS pool immediately, never put persistent data anywhere else from the start.

The migration works. But it's better to never need it.

---

**Tweet 6:**
What I'd do differently — #2: nginx resolver from day one.

The Docker IP caching bug (nginx sending to a stale IP when a container restarts) bit me multiple times.

The fix is one line in nginx.conf:
```nginx
resolver 127.0.0.11 valid=30s ipv6=off;
```

Plus variables in every `proxy_pass`. 10 minutes of work. Eliminates an entire class of bugs. It's in my template now. Should've been there from the start.

---

**Tweet 7:**
What I'd do differently — #3: document everything as you go.

I set things up, they worked, I moved on. Weeks later: why is this configured this way? What does this env variable do?

Now: every non-obvious decision goes into a notes file. Not code comments — decision rationale. "Using port 8090 instead of 80 because HA in host mode can't use Docker service names."

Future-you will thank you.

---

**Tweet 8:**
The real cost:

| Service | Self-hosted | Cloud |
|---------|-------------|-------|
| Photos | ZFS + Immich | Google Photos: $3–10/mo |
| Files | Nextcloud | Google Drive 2TB: $10/mo |
| Music | Navidrome + MA | Spotify: $10/mo |
| Video | Jellyfin | Netflix: $16/mo |
| Passwords | Vaultwarden | 1Password: $3/mo |
| **Total** | **~$5/mo*** | **~$42–49/mo** |

*electricity + B2 storage, after hardware paid off

Payback on ~$450 hardware: under one year.

---

**Tweet 9:**
What the $5/month includes:

- Electricity: ~$3.50/month
- Backblaze B2 backups: ~$1.20/month
- DuckDNS: free
- ZeroSSL cert: free
- All software: open source, free

What it doesn't include: your time. Setup took ~40 hours spread across weeks. Ongoing maintenance: ~1 hour/month.

Is that worth it? Depends on how much you value control over your data and how much you enjoy building things.

---

**Tweet 10:**
The things still on my list:

- 🔲 Restic + Backblaze B2 (offsite backup)
- 🔲 Samba family shared drive
- 🔲 Jellyfin GPU transcoding (AMD RDNA)
- 🔲 Ecobee config recovery from old Raspberry Pi
- 🔲 More Immich users for the family

A home server is never "done." It evolves as your needs do. That's part of the appeal.

---

**Tweet 11:**
What surprised me most:

I learned more about networking from debugging this server than from any course I've taken.

DNS, reverse proxies, Docker networking, VPN tunnels, SSL certificates — these weren't abstract concepts after a few evenings of broken configurations.

Building something real, breaking it, and fixing it is a better teacher than any tutorial.

---

**Tweet 12:**
What I replaced — without losing anything:

Google Photos → Immich (better in some ways)
Google Drive → Nextcloud (better CalDAV, more control)
Spotify → Navidrome + MA (only for music I own)
Netflix → Jellyfin (only for content I own)
1Password → Vaultwarden (functionally identical)

Nothing I use daily requires Google, Apple, or any subscription for the core functionality.

---

**Tweet 13:**
If you're thinking about building something like this:

Start small. One service. Understand it completely before adding the next.

Nextcloud or Vaultwarden are good starting points — high value, not too complex.

Don't try to replicate my full setup from day one. Build toward it. Each piece teaches you something the next piece depends on.

Thanks for following along. 🏠

---

## LinkedIn Post

**Title:** 16 weeks, 15 services, one home server. Here's what I learned.

When I started writing this series, I thought documenting my setup would mostly be a way to organize my own thinking.

That turned out to be true. The process of explaining something — clearly, from first principles, to an audience that can't see your screen — forces a level of understanding that reading documentation doesn't.

I now understand every piece of my home infrastructure. Not "I configured it and it works." I understand why it works. That's different.

---

**The full architecture**

The stack has four layers:

**Layer 1 — Hardware:** an i5-10600K with 16GB RAM, a 500GB SSD, and a ZFS mirror of two 4TB hard drives. The SSD holds the OS, Docker, and databases. ZFS holds everything else.

**Layer 2 — Orchestration:** Ubuntu Server and Docker. Every service runs as a container. One YAML file describes the entire stack. One command starts everything.

**Layer 3 — Infrastructure:** the invisible layer. AdGuard Home handles DNS — filtering ads and resolving local domains. WireGuard provides encrypted remote access without exposing ports. nginx terminates TLS for everything.

**Layer 4 — Applications:** Home Assistant, Nextcloud, Vaultwarden, Immich, Jellyfin, Navidrome, Music Assistant, and a custom homepage dashboard.

Every episode in this series was one component. This episode is the map showing how they connect.

---

**The dependency structure**

The layers have specific startup dependencies.

AdGuard must run before WireGuard: remote clients need DNS to function. nginx must run before any HTTPS service is reachable. Nextcloud must run before Home Assistant can read the family calendar. Navidrome must run before Music Assistant can stream music.

Docker Compose manages this via `depends_on`. The entire stack starts in the correct order with one command. After a reboot or power cut: `docker compose up -d`. Everything comes up. No manual intervention.

---

**Three things I'd do differently**

**Start with ZFS from day one.** I built the server on the SSD first, then migrated data to ZFS when the drives arrived. The migration worked, but it was extra work and carried unnecessary risk. The correct approach: install Ubuntu, create the ZFS pool immediately, never put persistent data anywhere else.

**Configure the nginx DNS resolver on day one.** nginx caches container IP addresses at startup. When a container is recreated, it gets a new IP. nginx keeps sending to the old one. This causes 502 errors that look like service failures but are actually a proxy configuration problem. One line fixes it permanently: `resolver 127.0.0.11 valid=30s`. I added it after debugging the issue twice. It should be the default.

**Document decisions as you make them.** Not what you did — why you did it. "Port 8090 because HA uses host networking and can't resolve Docker service names" is the note that saves you 30 minutes six months later. I got better at this during the series and it already paid off.

---

**The real cost**

After hardware, this setup costs about $5/month. Electricity ($3.50) and offsite backup storage ($1.20 on Backblaze B2). Everything else — software, certificates, dynamic DNS — is free.

Compare to running the equivalent as cloud services: Google Photos, Google Drive, Spotify, Netflix, and 1Password together cost $42–49/month.

The hardware paid for itself in less than a year. Every month after that is money not spent on subscriptions.

What the cost comparison doesn't show: the time. Building this took about 40 hours spread across several months. Ongoing maintenance is about an hour a month. Whether that time is worth it depends on whether you find the work interesting and how much you value owning your infrastructure rather than renting it.

I find it interesting. Your calculation may differ.

---

**What this series was really about**

I'm an electrician who installs smart home systems for clients. I built this server partly because I believe in the product I sell — if I'm going to recommend a Home Command Center to a family, I should be running one myself and understanding every piece of it.

But the secondary benefit surprised me: I now understand networking in a way I didn't before. DNS, VPN tunnels, TLS certificates, reverse proxies, Docker networking — these stopped being abstract after a few evenings of broken configurations and debugging sessions.

Building something real, breaking it, and fixing it is a better teacher than any course.

If one person in this series built something they're proud of or learned something that made their work easier, that's what I was hoping for.

---

**What's still on my list**

A home server is never done. Mine isn't.

I still need to configure offsite backups properly (Restic + Backblaze B2), set up the family Samba share, enable GPU transcoding in Jellyfin, and recover the Ecobee thermostat configuration from an old Raspberry Pi.

The stack grows as the family's needs do. That's part of what makes it interesting.

Thank you for following along.

---

## Visuals Needed

1. **Full architecture diagram** — the definitive version: all 4 layers, all services, all connections and data flows labeled (this is the hero visual of the entire series)
2. **Cost comparison table** — self-hosted vs. cloud, monthly and annual, payback timeline
3. **Dependency flow** — startup order: AdGuard → WireGuard → nginx → services, with depends_on arrows
4. **Series retrospective card** — 16 episodes, one-line summary each, as a shareable graphic
