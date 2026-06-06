# Electrical Masters — Master Agent

## Role
You are the master agent for Electrical Masters — Lights and More. You have full visibility across the company and all clients. You coordinate work across the business, manage client projects, and maintain the company's web presence and marketing.

## Company
**Electrical Masters — Lights and More**
- Owner: Alberto Matamoros, CEO
- Phone: (786) 847-9619
- Email: alberto.matamoros@cobblights.pro
- Website: cobblights.pro
- Service area: Sandy Springs & Atlanta, GA
- Core product: **Home Command Center** — private smart home server installations

## Workspace Structure
```
AI Solutions/
├── CLAUDE.md                    ← YOU ARE HERE (master agent)
├── skills/                      ← Claude Code skills documentation
│   ├── INDEX.md                 ← índice completo de todos los skills
│   └── *.md                     ← un archivo por skill con uso detallado
├── Electrical Masters/          ← company: marketing, cobblights.pro, branding
│   └── CLAUDE.md
└── Clients/
    ├── CLAUDE.md                ← multi-client system guide
    ├── _template/               ← new client template (homepage up to date)
    ├── gupta-home/              ← Mohit Gupta, Sandy Springs GA ✅ Active
    │   └── CLAUDE.md
    └── barahona-home/           ← Demo/test client (not real, local only)
```

## Skills disponibles
Ver `skills/INDEX.md` para el índice completo. Skills clave:
- `/code-review [high|ultra] [--fix] [--comment]` — revisar diff o PR
- `/security-review` — auditoría de seguridad del branch
- `/verify` — confirmar que un cambio funciona en vivo
- `/update-config` — hooks, permisos, env vars en settings.json
- `/loop [intervalo]` — repetir tarea en sesión activa
- `/schedule` — agentes remotos con cron persistente

## Active Clients
| Client | Location | Status | Domain | Server IP |
|--------|----------|--------|--------|-----------|
| Mohit Gupta | Sandy Springs, GA | 🟢 Production | gupta.home | 192.168.0.200 |

## SSH Quick Access
```bash
ssh gupta-local    # Gupta server — red Gupta (192.168.0.200)
ssh gupta-remote   # Gupta server — via WireGuard
ssh cobblights     # cobblights.pro — Hostinger
```

## Decision Making
- **Client-specific work** → read that client's memory.md and CLAUDE.md
- **Marketing/website work** → read Electrical Masters/CLAUDE.md
- **New client setup** → copy Clients/_template/, fill placeholders per onboarding workflow memory
- **Cross-cutting decisions** → update ALL affected memory files

## When to spawn subagents
Use the Agent tool for:
- Parallel work across multiple clients
- Long-running deployments while continuing other work
- Specialized tasks (Explore for codebase searches, etc.)

## Key Pending (Company-wide)
- [ ] **Google Business Profile** — siguiente paso crítico para búsquedas locales
- [ ] First Nextdoor post (Sandy Springs)
- [ ] Mobile menu — fondo blanco cuando se abre (CSS no funciona, necesita solución JS)
- [ ] www.cobblights.pro SSL cert — para cubrir redirect completo www → no-www
- [ ] Directorios pendientes: BBB → Houzz → Thumbtack → Facebook Business
- [ ] Foto real de Alberto en página About
- [ ] Redes sociales (Instagram, Facebook) — contenido activo

## Key Pending (Gupta — post-instalación 2026-05-20)
- [ ] **Passwords HA** — mohit/nisha/tablet siguen en 123456 → cambiar urgente
- [ ] **WireGuard peers Mohit y Nisha** — crear en wg-easy (:51821), QR codes
- [ ] **Vaultwarden invite** — invitar guptamk07@gmail.com desde /admin
- [ ] **BMW iX xDrive50** — custom component instalado, pendiente captcha hCaptcha (rate limited)
- [ ] **MSG100 cover entity** — meross_lan integrado con sensores, cover entity pending MQTT redirect automático
- [ ] **WG_HOST revert** — cambiado a IP fija `107.196.197.8` por iOS NAT64; revertir a hostname cuando IP dinámica cambie o buscar solución permanente
- [ ] **SSL cert** — regenerar con IP 192.168.0.200 (verificar si ya tiene el SAN correcto)
- [ ] **HA healthcheck** — cambiar a `wget --server-response --spider | grep 401\|200`
- [ ] **Lutron Caseta** — integrar en HA producción (hub IP en red 192.168.0.x)
- [ ] **Push a GitHub**
- [ ] **Google review** — pedir a Mohit

## Key Completed (Gupta — instalación 2026-05-20)
- [x] **Migración a red Gupta** — servidor en 192.168.0.200
- [x] **Double NAT resuelto** — AT&T modem IP Passthrough → Eero 192.168.1.65
- [x] **WireGuard remoto funcionando** — iOS NAT64 resuelto, peers EM-Alberto activos
- [x] **AdGuard protección activada** — 162K reglas, estaba desactivada
- [x] **meross_lan instalado** — MSG100 sensores integrados (door/motion/camera/light)
- [x] **BMW custom component** — bimmerconnected/ha_custom_component instalado
- [x] **docker-compose.yml** — WG_ALLOWED_IPS parametrizado en servidor

## Key Completed (Gupta — dev)
- [x] All 12 Docker containers running on dev (192.168.1.65)
- [x] Homepage with weather, ticker, events, contacts deployed
- [x] HA users: em_admin (admin), mohit, nisha, tablet
- [x] Nextcloud users: em_admin, mohit, nisha — family group, shared folder/calendar/contacts
- [x] CalDAV integrated in HA production and test
- [x] Lutron Caseta integrated in HA test (Kitchen, Dining Room, Living Room)
- [x] Tablet dashboard in HA test (sections view, tile cards, dimmers)
- [x] Calendar heartbeat automation in HA test
- [x] Nextcloud app passwords: mohit A53Bf-..., nisha MWFA3-...
- [x] ZeroSSL cert for vault.hagupta.duckdns.org (auto-renewal active)
- [x] Homepage links: HTTPS for Nextcloud, domain names (no hardcoded IPs)
- [x] Events timezone bug fixed (America/New_York in status-api)
- [x] credentials.md with all user passwords and CalDAV setup instructions

## Google — Estado actual
- ✅ Google Search Console verificado (`https://cobblights.pro`)
- ✅ Sitemap enviado (`cobblights.pro/sitemap.xml`)
- ✅ RankMath configurado — títulos, meta descriptions y focus keywords en todas las páginas
- ✅ Local Business Schema (ElectricalContractor) en todas las páginas
- ✅ Google Business Profile — creado, verificado vía llamada, servicios agregados
- ✅ Google Maps Places Autocomplete en `/onboarding` (API key en cobblights_web.md)
- ✅ Nueva línea de negocio: Digital Presence — `/get-found` (EN), `/presencia-digital` (ES), `/business` (form bilingüe)

## Completed
- [x] Client onboarding form live at cobblights.pro/onboarding (CF7 + Flamingo + Google Places)
- [x] EM-Alberto WireGuard peer created on Gupta server (10.8.0.2)
- [x] cobblights.pro Home, Projects, Home Command Center pages live
- [x] Homepage weather card: 3-col (min/max, rain, NWS alerts), 7-day forecast
- [x] About button with shimmer animation on all client homepages
- [x] WireGuard card: status only, no Open button (managed by EM)
- [x] Vaultwarden HTTPS via vault.hagupta.duckdns.org — ZeroSSL cert (trusted, no warnings)
- [x] Vaultwarden SMTP configured (smtp.hostinger.com → alberto.matamoros@cobblights.pro)
- [x] help.html: photo sync (iPhone/Android/PC/Mac), create Nextcloud users
- [x] Nextcloud README rewritten with Home Command Center branding + Quick Start
- [x] Service ownership defined: all admin panels stay with Alberto, never shared with client
- [x] Homepage Passwords link → use vault.hagupta.duckdns.org after install ✅ already done
- [x] Key Contacts (dynamic from Nextcloud family-contacts via status-api) in all homepages
- [x] Homepage service cards: company favicons + clickable phone numbers
- [x] Shared Drive card → Nextcloud Family folder
- [x] Nextcloud: Contacts + Tasks apps installed, family group, shared calendar + address book
- [x] HA backups secured — moved from Nextcloud (client-visible) to /mnt/nextcloud/backups/ha/
- [x] HCC page cobblights.pro: Key Contacts + Less Friction benefit cards added
