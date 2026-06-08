# Episode 12 — Media Stack

## My Notes

Three services make up the media stack: Jellyfin (movies and TV), Navidrome (music library), and Music Assistant (multi-room audio distribution). They work independently but together they cover everything I used to pay Netflix and Spotify for.

**Jellyfin:** Self-hosted media server. Think Plex, but fully open source with no required account. Movies and TV shows live at `/mnt/data/media` (ZFS `tank/media`). Jellyfin scans the library, fetches metadata (posters, descriptions, ratings) from TMDB, and serves everything through a web UI or native apps on any device. I have 25GB of movies.

**GPU transcoding (pending):** My AMD RDNA GPU supports hardware-accelerated video transcoding via `/dev/dri/renderD128`. Without it, Jellyfin uses CPU for transcoding — if the client device can't play a file natively, the CPU decodes and re-encodes in real time, which is slow and hot. With GPU transcoding, this takes milliseconds. Still on my to-do list — requires mapping the device into the container.

**IPTV via iptv-org:** Free M3U playlists for live TV from public broadcasters worldwide. I use it for Honduran and Colombian channels. URL pattern: `https://iptv-org.github.io/iptv/countries/{cc}.m3u` where `cc` is the ISO 3166-1 alpha-2 country code. RCN and Caracol from Colombia aren't in the list. Telemundo, CNN en Español, and public broadcasters are.

**Navidrome:** Subsonic-compatible music server. My music library lives at `/mnt/data/music` (ZFS `tank/music`). Navidrome scans it, shows album art, and serves it via the Subsonic API — so any Subsonic client app works. The iOS app I use is Amperfy.

**Music Assistant:** This is the bridge between Navidrome and physical speakers. MA connects to Navidrome via Subsonic protocol and to HA via native integration. When I tap play in the MA interface or say "play jazz in the kitchen" via HA, MA streams from Navidrome to the target speakers — Sonos Move, Sonos SL pair, SHIELD, TVs. Multi-room sync works.

**The YT Music + PO Token setup:** MA can also stream from YouTube Music via `yt-dlp`. To get high-quality streams, yt-dlp needs a "PO Token" (proof of origin). I run a separate `bgutil-ytdlp-pot-provider` container that generates tokens automatically. URL: `http://192.168.1.200:4834/get_pot`. MA is configured to hit this endpoint. Tokens expire periodically and need renewal.

**TuneIn and Radio Browser:** MA also connects to TuneIn (my account: casamatamorosbarahona, no email to sign in) and Radio Browser (30,000+ free stations). These give live radio from anywhere in the world.

---

## Twitter Thread

**Tweet 1 (hook):**
My living room TV plays movies from my server.
My kitchen speaker plays music from my library.
My porch speaker plays the same song, in sync.

Netflix and Spotify: replaced. Here's the stack. 🧵

(Episode 13 of my home server series)

---

**Tweet 2:**
Three services. Three jobs.

**Jellyfin** → movies and TV shows you own
**Navidrome** → your local music library
**Music Assistant** → streams music to every speaker in sync

They run independently but connect through Home Assistant into a single control surface.

---

**Tweet 3:**
Jellyfin: self-hosted media server.

```yaml
jellyfin:
  image: jellyfin/jellyfin
  ports:
    - "8096:8096"
  volumes:
    - ./jellyfin/config:/config
    - /mnt/data/media:/media
```

Point it at your movie folder. Jellyfin scans, fetches metadata from TMDB, shows posters and descriptions.

No account required. No phone-home. All data stays local.

---

**Tweet 4:**
Free live TV via iptv-org.

Public broadcasters from 200+ countries publish free M3U playlists:

```
Honduras: https://iptv-org.github.io/iptv/countries/hn.m3u
Colombia: https://iptv-org.github.io/iptv/countries/co.m3u
```

Add as a "Live TV" source in Jellyfin. Public channels, news, sports — no subscription.

Just note: not every channel is in the list (major private networks often aren't).

---

**Tweet 5:**
GPU transcoding is the Jellyfin upgrade worth doing.

Without it: client device can't play a file natively → Jellyfin CPU-transcodes in real time → slow, fan spins up.

With it: AMD/NVIDIA GPU handles transcoding in milliseconds → fast, efficient.

Requires mapping the GPU device into the container:
```yaml
devices:
  - /dev/dri/renderD128:/dev/dri/renderD128
```

My GPU (AMD RDNA4) already required the HWE kernel to work at all (ep02). Getting hardware transcoding working on top of that is the next step. Still on my to-do list. Current setup works but the CPU runs warm on 4K.

---

**Tweet 6:**
Navidrome: Subsonic-compatible music server.

```yaml
navidrome:
  image: deluan/navidrome
  ports:
    - "4533:4533"
  volumes:
    - /mnt/data/music:/music:ro
    - ./navidrome:/data
```

Scans your music folder, shows albums and artists, serves everything via the Subsonic API.

Any Subsonic client app works: Symfonium, Amperfy, Ultrasonic.

---

**Tweet 7:**
Uploading music to Navidrome:

SFTP to your server (Cyberduck works great):
- Host: `[SERVER_IP]`
- Port: 22
- User/password: your server credentials
- Navigate to: `/mnt/data/music/`

After uploading: Navidrome UI → ☰ → Scan Library.

Tip: edit metadata with MusicBrainz Picard before uploading. Tags determine how albums and artists appear.

---

**Tweet 8:**
Music Assistant is what makes music actually good.

It connects to Navidrome (via Subsonic), YouTube Music, TuneIn, and Radio Browser.

One interface. Every source. Stream to any speaker — Sonos, Chromecast, SHIELD, smart TV — individually or all in sync.

---

**Tweet 9:**
Multi-room audio in practice:

MA is connected to Home Assistant.
HA automation: "when good morning routine runs → play smooth jazz in kitchen."
MA finds "smooth jazz" in my Navidrome library and queues it to the kitchen Sonos.

Or: tap "play everywhere" in the MA interface → all speakers sync instantly.

---

**Tweet 10:**
YouTube Music integration via yt-dlp + PO Token.

yt-dlp needs a "proof of origin" token to stream YouTube Music at full quality. I run a separate container that generates tokens automatically:

```yaml
yt-po-token:
  image: brainicism/bgutil-ytdlp-pot-provider
  ports:
    - "4834:4416"
```

MA is configured to hit `http://[SERVER_IP]:4834/get_pot`. Tokens expire monthly — need manual renewal.

---

**Tweet 11:**
The music sources in Music Assistant:

- ✅ Navidrome — local library, always available
- ✅ YouTube Music — with PO token
- ✅ TuneIn — live radio (30,000+ stations)
- ✅ Radio Browser — free, no account
- 🔲 Spotify — Connect protocol (free tier limited)

Between local library + YT Music + radio, I haven't found anything I wanted to play that wasn't available.

---

**Tweet 12:**
The speakers I have connected:

Sonos Move (porch), Sonos SL pair (living room), Sonos Hub, NVIDIA SHIELD (living room TV), another SHIELD (bedroom), LG OLED, LG UR8000, TCL Roku, 2× Fire TV.

All of them appear as targets in Music Assistant. All controllable from HA automations or the MA web UI.

---

**Tweet 13:**
Next week: the homepage dashboard.

One URL. Weather, family calendar, service status, storage usage, recent backups. Built with plain HTML, CSS, and JavaScript — no framework.

Follow for weekly posts on building a private home server from scratch. 👇

---

## LinkedIn Post

**Title:** I replaced Netflix and Spotify with services running on my home server.

Not completely — there are movies and albums I don't own. But for the content I have and the music I've bought over the years, I don't need either service anymore.

Here's what replaced them and how the pieces connect.

---

**Jellyfin: your movies and TV**

Jellyfin is a self-hosted media server. You point it at a folder of movies and TV shows. It scans them, fetches metadata and posters from TMDB, and serves them through a web UI or native apps on any device — Roku, Apple TV, Android TV, browser.

The practical experience: open Jellyfin on the living room TV, browse your library, click play. It's indistinguishable from Netflix except the content is what you own, not what a streaming service decides to license.

There's no required account, no phone-home behavior, no data leaving your network. The metadata fetches are external (TMDB), but your viewing history and library stay local.

One feature I haven't enabled yet: GPU hardware transcoding. When a device can't play a file natively, Jellyfin converts it on the fly using the CPU — which runs warm on 4K files. My AMD GPU supports hardware transcoding via the `/dev/dri/renderD128` device, which would make this near-instant. It's on the list.

---

**Free live TV**

A GitHub project called iptv-org maintains free M3U playlists from public broadcasters in over 200 countries. I use Honduras and Colombia because that's where my family is from.

The playlists are free, legal (public broadcasts), and maintained by a community. You add them as a Live TV source in Jellyfin. Major private networks (like Colombia's RCN or Caracol) aren't included — only publicly broadcast channels. But for news, public programming, and events, it covers a lot.

---

**Navidrome: your local music library**

Navidrome is a self-hosted music server that speaks the Subsonic API — the same protocol used by hundreds of music apps over the years.

You point it at your music folder on the server. It scans, organizes by album and artist, fetches cover art, and serves everything via the API. Any Subsonic-compatible app on iOS or Android connects to it. I use Amperfy.

My 3.3GB music library — about ten years of purchased and ripped music — is now accessible from any device, with album art and proper organization, served from my ZFS mirror.

---

**Music Assistant: the glue**

Navidrome serves music. Music Assistant makes it actually reach your speakers.

MA is a multi-room audio platform that connects to music sources (Navidrome, YouTube Music, TuneIn, Radio Browser) and to audio targets (Sonos, Chromecast, SHIELD, smart TVs). It integrates natively with Home Assistant, which means automations can control music: "when the morning routine fires, play smooth jazz in the kitchen."

The multi-room sync works in practice. I tap "play everywhere" in the MA interface and every speaker in the house — Sonos Move, Sonos SL pair, SHIELD in the bedroom, TVs in different rooms — starts the same song simultaneously.

---

**YouTube Music streaming**

MA can stream from YouTube Music via yt-dlp, which means my local library and YouTube Music's catalog are available from the same interface.

There's a technical requirement: yt-dlp needs a "proof of origin" token (PO token) to access full-quality YouTube Music streams. I run a small container that generates these tokens automatically. MA is configured to hit it before every YouTube Music request.

The tokens expire periodically and need manual renewal — about once a month. It's the one maintenance task this stack requires that I can't fully automate.

---

**What I still pay for**

I'm honest about what this replaces and what it doesn't.

My local library is well-covered. But for new releases I don't own, for discovering music I don't have, for movies I haven't bought — I still use streaming services occasionally.

The goal isn't to eliminate streaming entirely. It's to own what I have, keep my family's media accessible on my terms, and reduce the dependency on any single service or their pricing decisions.

---

Next week: the homepage dashboard. A custom HTML/CSS/JS page that shows everything about the house in one place — and how it's built on top of a Flask API that reads from the server directly.

What media content would be hardest for you to replace if your streaming services disappeared tomorrow?

---

## Visuals Needed

1. **Media stack diagram** — Jellyfin (movies/TV) + Navidrome (music) + Music Assistant (distribution) → speakers, connected via HA
2. **Music flow diagram** — library file → Navidrome → MA → Sonos/SHIELD/TV (multi-room)
3. **Jellyfin library screenshot** — movie grid UI (sanitized, generic movie posters)
4. **MA sources + targets grid** — sources (Navidrome, YT Music, TuneIn) → targets (list of speakers)
