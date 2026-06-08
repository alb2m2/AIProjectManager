# Episode 11 — Immich

## My Notes

Immich is Google Photos, self-hosted. It has facial recognition, people grouping, map view (GPS metadata), albums, shared albums, and automatic mobile backup. The iOS app runs in the background and uploads new photos and videos automatically — the same experience as Google Photos but your server gets them, not Google.

**The stack inside Immich:**
Immich is actually 4 containers: `immich-server` (the main API), `immich-machine-learning` (face recognition, smart search), `immich-postgres` (a specialized PostgreSQL with pgvecto-rs for vector similarity search), and `immich-redis` (job queue). The complexity is hidden — docker-compose handles all of it.

**pgvecto-rs:**
Regular PostgreSQL doesn't support vector operations needed for "find similar photos" and face clustering. Immich uses a fork called `tensorchord/pgvecto-rs:pg14-v0.2.0`. The configuration quirk: `wal_compression=on` uses boolean syntax in pg14, not `lz4` (which is a pg15+ value). This broke my first setup.

**Storage on ZFS:**
Photos and videos live at `/mnt/data/photos` (ZFS `tank/photos`). The upload location is set via `IMMICH_UPLOAD_LOCATION` in `.env.local`. The database lives on SSD (`~/ha-project/immich-db/`) — it's 1.6GB and grows with every face recognition run.

**The nginx IP caching bug (and fix):**
This is the bug I diagnosed during the ZFS migration session. Immich-server was recreated and got a new Docker IP. nginx had the old IP cached. Fix: `resolver 127.0.0.11 valid=30s` + variable in proxy_pass. Described in ep07 — this is where it first showed up.

**Mobile backup setup:**
iOS app → Add Server → `https://casamatamoros.duckdns.org:4433` → log in with Immich credentials → enable background backup. The app uploads in background over WiFi. Over WireGuard VPN it can also upload when away from home.

**Partner sharing:**
I share my library with my wife (and she shares back). We each see the other's photos in the shared view. Not the same as a merged library — our individual libraries stay separate, but we can browse each other's.

**External access:**
Available via `https://casamatamoros.duckdns.org:4433`. From inside the network, AdGuard resolves the domain to the local IP so it goes directly to the server. From outside, WireGuard tunnel first, then same URL.

---

## Twitter Thread

**Tweet 1 (hook):**
My wife's iPhone backs up every photo to our home server automatically.

Facial recognition runs locally. Map view works. Shared albums work.

Google never sees a single image.

Here's Immich — Google Photos for your home server. 🧵

(Episode 12 of my home server series)

---

**Tweet 2:**
Immich is a self-hosted photo and video library.

Features that match Google Photos:
- Automatic mobile backup
- Facial recognition and people grouping
- GPS map view
- Albums and shared albums
- Smart search ("photos of the beach in 2024")
- Partner sharing

All running locally on your server.

---

**Tweet 3:**
Under the hood, Immich is 4 containers:

```
immich-server          → API, web UI
immich-machine-learning → face recognition, CLIP search
immich-postgres        → specialized PostgreSQL (pgvecto-rs)
immich-redis           → job queue
```

The specialized PostgreSQL is needed for vector similarity search — how "find photos similar to this one" works.

docker-compose manages all four as a unit.

---

**Tweet 3b:**
The pgvecto-rs PostgreSQL has one gotcha.

The config option `wal_compression=on` accepts a boolean in pg14. I set it to `lz4` (which is valid in pg15+). The container refused to start with a cryptic error.

Fix:
```yaml
POSTGRES_INITDB_ARGS: "--data-checksums"
# wal_compression: on  ← boolean, not 'lz4'
```

Not documented anywhere obvious. Check the Immich GitHub issues if the DB container refuses to start.

---

**Tweet 4:**
Storage setup:

```yaml
# .env.local
IMMICH_UPLOAD_LOCATION=/mnt/data/photos
```

All uploaded photos and videos go to `/mnt/data/photos` on the ZFS mirror.

The database (faces, metadata, search indexes) lives separately on the SSD for fast random access. It grows to ~1.5GB quickly once face recognition starts running.

---

**Tweet 5:**
The iOS app backup is identical to Google Photos.

1. Install "Immich" from the App Store
2. Add server: `https://[DUCKDNS_DOMAIN]:4433`
3. Log in
4. Enable background asset backup

New photos and videos upload automatically in the background, over WiFi. You can also manually trigger a backup or set it to run over cellular.

---

**Tweet 6:**
Face recognition runs automatically after upload.

Immich clusters faces into "people" groups. You name them. Over time the library becomes searchable by person.

This runs on the `immich-machine-learning` container — locally, on your server, using your CPU/GPU. No photo ever leaves your network for recognition.

---

**Tweet 7:**
Partner sharing:

Settings → Sharing → Add partner → [family member's Immich account]

You see their photos in a shared view. They see yours. Individual libraries stay separate.

Useful for: parents wanting to see kids' photos, spouses sharing a common history.

---

**Tweet 8:**
A PostgreSQL quirk that broke my setup:

```yaml
# Wrong (pg15+ syntax):
command: postgres -c wal_compression=lz4

# Right (pg14 boolean syntax):
command: postgres -c wal_compression=on
```

Immich uses pg14. The `lz4` value is only valid in pg15+. With `lz4`, the container exits immediately with no useful error message.

Always check the Immich documentation for the exact PostgreSQL version they're using before copying configs from older guides.

---

**Tweet 9:**
The nginx upstream caching bug (brief callback to ep8):

When I migrated data to ZFS, I recreated the Immich containers. The new `immich-server` got a different Docker IP.

nginx had the old IP cached. 502 Bad Gateway.

Fix: `resolver 127.0.0.11 valid=30s` + variable proxy_pass in nginx. Re-resolves every 30s. Container restarts become invisible.

---

**Tweet 10:**
Immich gets a `client_max_body_size 50000M` in nginx.

iPhones shoot 4K video. A single clip can be 500MB–2GB.

nginx's default max request size is 1MB. Without this setting, video uploads fail silently or with a confusing 413 error. Set it high from day one.

---

**Tweet 11:**
Web interface lives at `https://[DUCKDNS_DOMAIN]:4433`.

You can browse, search, create albums, and manage the library from any browser — on the local network or via WireGuard from anywhere.

The web UI also has an admin panel for managing users, storage policies, and machine learning jobs.

---

**Tweet 12:**
What Immich can't replace (yet):

- Google's "Memories" surface — Immich has it but it's less refined
- Google Lens identification — Immich's object search is good but not at Google's level
- Sharing externally (to non-Immich users) — limited compared to Google Photos share links

The gap closes with every release. It's already good enough that I don't miss Google Photos.

---

**Tweet 13:**
Next week: the media stack.

Jellyfin for movies and TV. Navidrome for your local music library. Music Assistant to stream it to every speaker in the house simultaneously.

Follow for weekly posts on building a private home server from scratch. 👇

---

## LinkedIn Post

**Title:** My family's photos are backed up automatically. No Google, no iCloud, no monthly fee.

Every photo my wife takes on her iPhone backs up to our home server. Automatically, in the background, over WiFi.

Facial recognition runs on the same server. The map view works. Albums work. She can browse our entire photo history from any browser or from the app on her phone.

The experience is nearly identical to Google Photos. The difference is where the photos end up.

---

**What Immich does**

Immich is a self-hosted photo and video library. It was designed from the beginning to match Google Photos' core features: automatic mobile backup, facial recognition and people grouping, GPS map view, albums, shared albums, and smart search.

It runs on my home server as four Docker containers: the main API server, a machine learning container for face recognition and semantic search, a specialized PostgreSQL database for vector similarity operations, and a Redis queue for background jobs. The complexity is hidden behind docker-compose — starting Immich is the same single command as starting any other service.

---

**What "self-hosted facial recognition" actually means**

When you upload photos to Google Photos, Google's servers analyze them. Their models identify faces, cluster them by person, and tag them across your library. The compute happens in Google's infrastructure.

With Immich, the `immich-machine-learning` container does the same work on my server. When new photos are uploaded, Immich queues them for analysis. The machine learning container processes them — identifying faces, running CLIP embeddings for semantic search — using my CPU.

No photo leaves my network for analysis. No company's model sees my family's faces. The results are stored in my database.

The quality is genuinely good. Not quite Google's level, but close enough that I don't miss the alternative.

---

**Storage and the database separation**

Photos and videos live on ZFS at `/mnt/data/photos` — on the redundant mirror. If a drive fails, no photos are lost.

The database — which stores face clusters, metadata, search embeddings, and album structures — lives on the SSD. It's about 1.5GB and grows with every face recognition run. Database operations need random I/O that spinning drives handle poorly. SSD for the database, ZFS mirror for the files.

---

**A PostgreSQL quirk worth documenting**

Immich uses a specialized PostgreSQL image called pgvecto-rs, which adds vector similarity operations that standard PostgreSQL doesn't support. These power the "find similar photos" and "search by description" features.

When I was configuring it, I copied a configuration line from an older guide: `wal_compression=lz4`. The container exited immediately with no useful error message.

The issue: `lz4` is a valid value for `wal_compression` in PostgreSQL 15 and later. Immich's image uses PostgreSQL 14, which uses boolean values — `on` or `off`. The correct line is `wal_compression=on`.

I spent longer on this than I'd like to admit. It's documented now.

---

**The mobile backup experience**

The Immich iOS app runs in the background and uploads new photos and videos automatically. Setup takes about two minutes: install the app, add the server URL, log in, enable backup.

When I'm on my home WiFi, uploads happen without me thinking about it. When I'm traveling with WireGuard active, the same sync works over the VPN tunnel.

My wife's library has been backing up for months. Neither of us thinks about it. The photos just appear in the library.

---

**What's still missing**

Immich can't fully replace Google Photos yet. External sharing (sending a photo link to someone who doesn't have an Immich account) is more limited. The "Memories" surface exists but is less polished. Object recognition isn't at Google's level.

The gap closes with each release. Immich is actively developed and moves fast. For our use case — family library, automatic backup, shared view between household members — it's already complete.

---

Next week: the media stack. Jellyfin for movies and TV. Navidrome for music. Music Assistant to stream from any speaker in the house simultaneously.

What would it take for you to stop using cloud photo storage?

---

## Visuals Needed

1. **Immich architecture diagram** — 4 containers (server, ML, postgres, redis) + ZFS storage + SSD database
2. **iOS app backup screenshot** — the Immich iOS app backup settings screen (sanitized)
3. **Face recognition flow** — upload → ML queue → face detection → people cluster → named person
4. **Partner sharing diagram** — two accounts, each seeing the other's shared view
