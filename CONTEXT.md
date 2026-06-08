# Project: Home Assistant — Electrical Masters

## Client
- **Name:** Electrical Masters - Lights and More
- **Branding:** orange and navy blue, house with lightbulb icon
- **All client-facing documentation must include this branding**

---

## Server

| Field | Value |
|---|---|
| Hostname | `hagupta` |
| OS | Ubuntu 24.04 LTS |
| User | `ha_mohit` |
| Static IP | `192.168.1.65` |
| Gateway | `192.168.1.1` |
| Network interface | `eno1` |
| RAM | 16 GB DDR5 |
| Storage | 512 GB SSD |

**Connect:**
```bash
ssh ha_mohit@192.168.1.65
```

---

## Services Stack

| Service | Port | Notes |
|---|---|---|
| Home Assistant Production | `8123` | |
| Home Assistant Testing | `8124` | |
| WireGuard VPN | `51820/udp` | |
| AdGuard Home | `3000` (UI) / `53` (DNS) | |
| DuckDNS | — | Dynamic DNS |

- Each environment has its own `.env` file
- Client network: dynamic IP range `10.0.x.x`

---

## Project Status

- [x] Ubuntu 24.04 server configured
- [x] Static IP assigned (`192.168.1.65`)
- [x] Services stack defined
- [x] Per-environment `.env` files planned
- [ ] **Next step: install Docker**
- [ ] Spin up HA containers (prod + testing)
- [ ] Configure WireGuard
- [ ] Configure AdGuard
- [ ] Configure DuckDNS
- [ ] CalDAV integration (iCloud Calendar + Reminders)
- [ ] Web dashboard (PWA for tablet)

---

## Dashboard

- Cozyla-inspired design, for tablet in landscape mode (fixed screen)
- Widgets: weather, room lighting, iCloud calendar, iCloud reminders, energy, music, automation scenes
- Suggested stack: PWA in HTML/CSS/JS or React, connected to HA REST/WebSocket API
- iCloud integration via CalDAV from the `hagupta` server
- Initial mockup completed in claude.ai

---

## Architecture Notes

- Docker Compose to orchestrate all services
- One `.env` for production, one for testing
- WireGuard for secure remote access to the server
- AdGuard as local DNS with ad filtering
- DuckDNS for dynamic domain accessible from outside the network

---

## Quick Command Reference (post-Docker)

```bash
# Check running services
docker compose ps

# View HA production logs
docker compose logs -f homeassistant-prod

# Restart a service
docker compose restart homeassistant-prod
```
