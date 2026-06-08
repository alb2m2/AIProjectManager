# Electrical Masters — Multi-Client Agent System

## Deployment Tools

### New client (Day 1 — Alberto's home)
```bash
cd "AI Solutions/Clients"
python3 new-client.py          # paste onboarding email → creates full client folder
```
Parses the cobblights.pro/onboarding email, fills all template tokens, generates passwords,
creates `.env.local`, updates `~/.ssh/config`. Dev IP standard: `192.168.1.100`.

### Installation day (Day 2 — client's home)
```bash
cd "AI Solutions/Clients/[client]-home"
python3 configure.py           # auto-detects network, replaces dev→prod IP everywhere
python3 configure.py --dry-run # preview only, writes nothing
```
Replaces dev IP with client IP in all local files, then SSHes to server and applies:
UFW, SSL cert, AdGuard, Nextcloud OCC, Docker restart. Gate: VPN from mobile data before leaving.

## Structure
```
Clients/
├── new-client.py  ← TOOL: create new client from onboarding email
├── _template/     ← source of truth for new clients (mirrors gupta-home features)
│   └── configure.py  ← copied to each client by new-client.py
├── gupta-home/    ← Mohit Gupta, Sandy Springs GA ✅ Active
│   └── configure.py  ← TOOL: dev→prod migration for this client
└── [next-client]-home/
```

## Starting a new client session
1. Open the client's folder in Claude Code
2. The agent reads that client's `memory.md` for full context
3. SSH alias: `ssh [client]-local` or `ssh [client]-remote`

## SSH Aliases (all in ~/.ssh/config)
| Alias | Host | When |
|-------|------|------|
| `cobblights` | 92.112.189.15:65002 | cobblights.pro always |
| `gupta-local` | 192.168.1.65 | dev network only |
| `gupta-remote` | 10.0.x.65 | via WireGuard (update after install) |

⚠️ **After installation day:** Update `gupta-remote` alias with real static IP (e.g. `10.0.1.65`)

## Remote Access Per Client
Each client server has an **EM-Alberto** WireGuard peer.
- **Before SSH-ing remotely:** activate WireGuard tunnel first
- **Config file:** `Electrical Masters/vpn tunnels/[Client].conf`
- **Dev/testing config:** `Clients/[client]-home/EM-Alberto-local.conf`

## Remote Update Procedures
| Component | Command |
|-----------|---------|
| Homepage | `scp -i ~/.ssh/claude_agent [file] ha_[firstname]@[IP]:/home/ha_[firstname]/ha-project/homepage/` |
| docker-compose | `scp` then `docker compose --env-file .env.local up -d [service]` |
| HA config | `scp file.yaml ha_[firstname]@[IP]:/tmp/ && ssh [client]-local "docker cp /tmp/file.yaml homeassistant:/config/"` then reload ⚠️ never heredoc — Jinja2 `{{ }}` breaks shell |
| Nextcloud | `docker exec -u www-data nextcloud php /var/www/html/occ [command]` |
| status-api | `scp app.py` then `docker compose up -d --build --no-deps status-api` |
| nginx-proxy | `scp nginx.conf` then `docker exec nginx-proxy nginx -t && docker restart nginx-proxy` |
| Grocy | Browser via WireGuard VPN |

## Naming Convention
- System name: `[lastname]-home`
- Hostname: `h[lastname]` (e.g. hgupta)
- Username: `ha_[firstname]` (e.g. ha_mohit)
- DNS domain: `[lastname].duckdns.org`
- Homepage domain: `[lastname].home` (AdGuard DNS rewrite)

## New Client Onboarding Checklist
1. Copy `_template/` → `[client]-home/`
2. Fill `memory.md` with client info
3. Add SSH entries in `~/.ssh/config`
4. Create DuckDNS subdomain `[lastname].duckdns.org`
5. Deploy server stack (dev with `.env.local`)
6. Create EM-Alberto WireGuard peer (BEFORE installation day)
7. Send pre-delivery message + onboarding form link
8. Collect utility providers from client (via cobblights.pro/onboarding)
9. Installation day checklist (see installation_day.md memory)

## Template Standard
`_template/` mirrors `gupta-home/` (production reference).
Features in test (Barahona) that aren't in Gupta are NOT in the template.
When Gupta gets a new feature → copy to template with placeholders.
