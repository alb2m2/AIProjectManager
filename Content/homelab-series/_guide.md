# Homelab Series — Guide

## What This Is

A 16-episode weekly series teaching how to build a private home server from scratch. Based on my real setup. Posted on Twitter (threads) and LinkedIn (long-form). Published under **Alberto Matamoros** personal brand.

**The dual purpose:** I understand my own infrastructure better by explaining it. Readers learn to build theirs.

---

## Episode Map

| # | File | Title | Level | Status |
|---|------|-------|-------|--------|
| 00 | ep00-big-picture.md | The Big Picture | Beginner | Draft ✅ |
| 01 | ep01-hardware.md | Hardware | Beginner | Enriched ✅ |
| 02 | ep02-ubuntu-server.md | Ubuntu Server | Beginner | Enriched ✅ |
| 03 | ep03-docker.md | Docker & Compose | Beginner/Mid | Enriched ✅ |
| 04 | ep04-zfs.md | ZFS Storage | Mid | Enriched ✅ |
| 05 | ep05-adguard.md | AdGuard Home | Mid | Enriched ✅ |
| 06 | ep06-wireguard.md | WireGuard VPN | Mid | Enriched ✅ |
| 07 | ep07-nginx-ssl.md | nginx + SSL | Mid/Advanced | Enriched ✅ |
| 08 | ep08-home-assistant.md | Home Assistant | Mid | Draft ✅ |
| 09 | ep09-nextcloud.md | Nextcloud | Beginner/Mid | Enriched ✅ |
| 10 | ep10-vaultwarden.md | Vaultwarden | Beginner/Mid | Enriched ✅ |
| 11 | ep11-immich.md | Immich | Beginner/Mid | Enriched ✅ |
| 12 | ep12-media.md | Media Stack | Mid | Enriched ✅ |
| 13 | ep13-homepage.md | Homepage Dashboard | Advanced | Draft ✅ |
| 14 | ep14-backups.md | Backup Strategy | Mid/Advanced | Enriched ✅ |
| 15 | ep15-architecture.md | How It All Connects | All | Draft ✅ |

---

## Publishing Calendar

- **Cadence:** Every Monday
- **Twitter:** Thread goes live Monday morning
- **LinkedIn:** Same content reformatted, same day or Tuesday
- **Buffer:** Keep 2–3 episodes written ahead before publishing episode 0

---

## Episode File Format

Each episode has 4 sections:

```
## My Notes
What this component does, how it connects to the stack, the "aha moment."

## Twitter Thread
12–18 tweets. Tweet 1 = hook. Code blocks where useful. Final tweet = follow + preview of next week.

## LinkedIn Post
800–1200 words. Starts with a personal story. Ends with a question for readers.

## Visuals Needed
List of diagrams, screenshots, or architecture images to create before publishing.
```

---

## Voice & Style

**Core rule:** Alberto talks from experience, not from a textbook.

| Don't | Do |
|-------|-----|
| "WireGuard is a modern VPN protocol that uses..." | "I spent 4 hours debugging a VPN issue that turned out to be two routers fighting each other." |
| "ZFS provides data integrity through checksums..." | "I sleep well knowing my photos can't silently corrupt. Here's the feature that makes that possible." |
| "Docker containers are isolated environments..." | "Every service on my server lives in its own box. If Jellyfin crashes, Nextcloud doesn't even notice." |

**Audience progression:** Early episodes assume zero Linux knowledge. By episode 7 the reader has built enough context to follow advanced topics. Never condescend — explain the "why" before the "how."

**Twitter hook formulas (pick one per episode):**
- Bold claim: "I replaced 5 Google services. It costs $0/month after hardware."
- Confession: "I almost lost 33GB of photos because I didn't understand how Docker volumes work."
- Question: "What happens to your family photos when Google shuts down your account?"

**Code blocks:** Use real commands from the actual setup, sanitized:
- Replace `192.168.1.200` with `[SERVER_IP]`
- Replace DuckDNS tokens with `[DUCKDNS_TOKEN]`
- Replace passwords with `[PASSWORD]`

**Progression rule:** Each episode opens with a callback to the previous one. By ep15 the reader can see how everything connects.

---

## The Stack (reference)

```
Hardware
└── i5-10600K · 16GB RAM · AMD RDNA GPU
└── 500GB SSD (OS + Docker + DBs)
└── 2× 4TB HDD → ZFS mirror pool (tank)

OS: Ubuntu Server 24.04

Storage (ZFS datasets on /mnt/data/)
├── nextcloud/    — Nextcloud files + MariaDB
├── photos/       — Immich uploads
├── music/        — Navidrome library
├── media/        — Jellyfin movies/shows
├── backups/      — Home Assistant backups
└── shared/       — Samba family share (pending)

Services (Docker compose)
├── homeassistant       :8123  — smart home
├── nextcloud           :8090  — files/calendar/contacts
├── vaultwarden         :8888  — passwords
├── immich-server       :2283  — photos (nginx → :4433 HTTPS)
├── jellyfin            :8096  — media
├── navidrome           :4533  — music
├── music-assistant     :8095  — music multi-room
├── adguardhome         host   — DNS + filtering
├── wg-easy             :51821 — WireGuard VPN
├── nginx-proxy         :443/:4433/:8443 — HTTPS reverse proxy
├── homepage            :80    — dashboard
├── status-api          :8081  — custom Flask API
├── portainer           :9000  — Docker management
└── grocy               :9283  — groceries
```
