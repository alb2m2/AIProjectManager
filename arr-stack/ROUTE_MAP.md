# arr-stack — Route Map

## Architecture

```
INDEXERS (trackers)
      │
      ▼
 FlareSolverr ◄── Prowlarr ──────────────────────────────┐
                      │                                    │
              ┌───────┼───────┐                           │
              ▼       ▼       ▼                           │
           Radarr  Sonarr  Lidarr                         │
              │       │       │                           │
              └───────┼───────┘                           │
                      │ (download requests)               │
                      ▼                                   │
              qBittorrent ◄── gluetun (VPN killswitch)   │
                      │                                   │
              ┌───────┼───────┐                           │
              ▼       ▼       ▼                           │
         /movies  /shows  /music  ◄── Bazarr (subtitles) ┘
              │       │       │
              └───────┼───────┘
                      │ (libraries)
                      ▼
                  Jellyfin ◄── Jellyseerr (requests from users)
```

---

## Deployment Order

### Phase 1 — VPN first

1. Start gluetun: `docker compose up -d gluetun`
2. Verify: `docker exec CLIENT-gluetun wget -qO- https://ifconfig.me`
   - Must return an AirVPN IP, NOT your home IP
   - If it returns home IP: check WireGuard credentials in .env
3. Confirm port forwarding works:
   `docker exec CLIENT-gluetun wget -qO- http://localhost:${GLUETUN_PORT_FORWARDED}`
   (should time out, not refuse — means port is listening)

### Phase 2 — Torrent client

4. Start qBittorrent: `docker compose up -d qbittorrent`
5. Open: `http://SERVER_IP:8080` (default login: admin / adminadmin)
6. Settings → Downloads:
   - Default save path: `/downloads/complete`
   - Incomplete download path: `/downloads/incomplete` (enable checkbox)
7. Settings → Connection:
   - Listening port: set to `GLUETUN_PORT_FORWARDED` value
   - Disable UPnP and NAT-PMP
8. Settings → Advanced:
   - Network interface: leave blank (gluetun handles routing)
9. Add categories: movies, tv, music
   - Each with corresponding path: `/downloads/complete/movies`, etc.
10. Change password: Tools → Web UI → set strong password

### Phase 3 — Indexers

11. Start FlareSolverr + Prowlarr: `docker compose up -d flaresolverr prowlarr`
12. Open Prowlarr: `http://SERVER_IP:9696`
13. Settings → Indexers → Add FlareSolverr proxy:
    - URL: `http://CLIENT-flaresolverr:8191`
    - Tag: `flaresolverr`
14. Add indexers (public: 1337x, RARBG mirrors, YTS; private if you have accounts)
    - Assign `flaresolverr` tag to any Cloudflare-protected indexer
15. Settings → Apps → Add each arr app:
    - Radarr: `http://CLIENT-radarr:7878` + API key
    - Sonarr: `http://CLIENT-sonarr:8989` + API key
    - Lidarr: `http://CLIENT-lidarr:8686` + API key
16. Sync All — verify each app receives the indexers

### Phase 4 — Arr apps

> API keys are in each app at Settings → General → Security → API Key

**Radarr** (`http://SERVER_IP:7878`)
17. Settings → Media Management: Root folder → `/movies`
18. Settings → Download Clients → Add qBittorrent:
    - Host: `CLIENT-gluetun` (not qbittorrent — it shares gluetun's network)
    - Port: `8080`
    - Category: `movies`
19. Settings → Quality Profiles: set preferred quality (1080p or 4K)

**Sonarr** (`http://SERVER_IP:8989`)
20. Settings → Media Management: Root folder → `/tv`
21. Settings → Download Clients → Add qBittorrent (same as Radarr, category: `tv`)
22. Settings → Quality Profiles: set preferred

**Lidarr** (`http://SERVER_IP:8686`)
23. Settings → Media Management: Root folder → `/music`
24. Settings → Download Clients → Add qBittorrent (category: `music`)

### Phase 5 — Subtitles

**Bazarr** (`http://SERVER_IP:6767`)
25. Settings → Sonarr: URL `http://CLIENT-sonarr:8989` + API key
26. Settings → Radarr: URL `http://CLIENT-radarr:7878` + API key
27. Settings → Providers: add OpenSubtitles or Subscene (free accounts)
28. Settings → Languages: set wanted languages (e.g. English, Spanish)

### Phase 6 — Requests

**Jellyseerr** (`http://SERVER_IP:5055`)
29. First-run wizard: connect to Jellyfin using `JELLYFIN_URL` and `JELLYFIN_API_KEY`
30. Settings → Sonarr: `http://CLIENT-sonarr:8989` + API key, default quality + root folder
31. Settings → Radarr: `http://CLIENT-radarr:7878` + API key, default quality + root folder
32. Create user accounts for household members

---

## Port Reference

| Service | Port | Internal URL (Docker network) |
|---------|------|-------------------------------|
| qBittorrent | 8080 | `http://CLIENT-gluetun:8080` |
| Prowlarr | 9696 | `http://CLIENT-prowlarr:9696` |
| Radarr | 7878 | `http://CLIENT-radarr:7878` |
| Sonarr | 8989 | `http://CLIENT-sonarr:8989` |
| Lidarr | 8686 | `http://CLIENT-lidarr:8686` |
| Bazarr | 6767 | `http://CLIENT-bazarr:6767` |
| Jellyseerr | 5055 | `http://CLIENT-jellyseerr:5055` |
| FlareSolverr | — | `http://CLIENT-flaresolverr:8191` (internal only) |

> Replace `CLIENT` with the value of `CLIENT_ID` in .env.
> qBittorrent's internal address uses `CLIENT-gluetun` because it shares gluetun's network namespace.

---

## Common Issues

**gluetun won't connect**
- Re-download WireGuard config from airvpn.org — keys expire or rotate
- Try a different entry server: change `GLUETUN_SERVER_COUNTRIES` to a city

**qBittorrent shows home IP (DNS leak)**
- gluetun is not healthy yet — `docker logs CLIENT-gluetun`
- Restart: `docker compose restart gluetun && docker compose restart qbittorrent`

**Radarr/Sonarr can't reach qBittorrent**
- Use `CLIENT-gluetun` as the host, not `CLIENT-qbittorrent`
- qBittorrent shares gluetun's network, so gluetun is the hostname

**Downloads stuck in "importing"**
- Check that arr app and qBittorrent use the same `/downloads` path (both mount same host path)
- Permissions: run `chown -R PUID:PGID DOWNLOADS_PATH` on host

**Conflict with HCC stack ports**
- Change `PORT_*` values in .env before deploying
- Most common conflict: 8080 (used by some proxy configs) and 5055
