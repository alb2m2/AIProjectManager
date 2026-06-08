#!/usr/bin/env python3
"""
new-client.py — New Client Setup Tool
Electrical Masters — Home Command Center

Run from Clients/ after installing Ubuntu Server on the new hardware.
Paste the cobblights.pro/onboarding email when prompted.

Usage:
    python3 new-client.py
    python3 new-client.py --dry-run
"""

import sys, re, os, shutil, secrets, string, subprocess, json
from pathlib import Path
from datetime import datetime
try:
    import urllib.request as req
except ImportError:
    pass

DIR      = Path(__file__).parent          # Clients/
TEMPLATE = DIR / '_template'
MEMORY   = DIR.parent / '.claude' / 'projects'  # not used directly

DEV_IP_DEFAULT = '192.168.1.100'

# ── Colors ────────────────────────────────────────────────────────────────────
G,R,Y,C,B,D,X = '\033[92m','\033[91m','\033[93m','\033[96m','\033[1m','\033[2m','\033[0m'
def ok(m):   print(f"  {G}✓  {m}{X}")
def err(m):  print(f"  {R}✗  {m}{X}")
def warn(m): print(f"  {Y}⚠  {m}{X}")
def info(m): print(f"  {C}→  {m}{X}")
def sec(t):  print(f"\n{B}  {'─'*52}\n  {t}\n  {'─'*52}{X}")
def ask(prompt, default=None, required=True):
    hint = f" [{default}]" if default else (f" {R}[requerido]{X}" if required else " [opcional, Enter=saltar]")
    interactive = sys.stdin.isatty()
    while True:
        try:
            val = input(f"  {B}{prompt}{hint}: {X}").strip()
        except EOFError:
            return default or ''
        if val: return val
        if default: return default
        if not required: return ''
        if not interactive: return ''
        print(f"  {R}  Requerido.{X}")

# ── State abbreviation → timezone ─────────────────────────────────────────────
STATE_TZ = {
    'AL':'America/Chicago','AK':'America/Anchorage','AZ':'America/Phoenix',
    'AR':'America/Chicago','CA':'America/Los_Angeles','CO':'America/Denver',
    'CT':'America/New_York','DE':'America/New_York','FL':'America/New_York',
    'GA':'America/New_York','HI':'Pacific/Honolulu','ID':'America/Denver',
    'IL':'America/Chicago','IN':'America/Indiana/Indianapolis','IA':'America/Chicago',
    'KS':'America/Chicago','KY':'America/Kentucky/Louisville','LA':'America/Chicago',
    'ME':'America/New_York','MD':'America/New_York','MA':'America/New_York',
    'MI':'America/Detroit','MN':'America/Chicago','MS':'America/Chicago',
    'MO':'America/Chicago','MT':'America/Denver','NE':'America/Chicago',
    'NV':'America/Los_Angeles','NH':'America/New_York','NJ':'America/New_York',
    'NM':'America/Denver','NY':'America/New_York','NC':'America/New_York',
    'ND':'America/Chicago','OH':'America/New_York','OK':'America/Chicago',
    'OR':'America/Los_Angeles','PA':'America/New_York','RI':'America/New_York',
    'SC':'America/New_York','SD':'America/Chicago','TN':'America/Chicago',
    'TX':'America/Chicago','UT':'America/Denver','VT':'America/New_York',
    'VA':'America/New_York','WA':'America/Los_Angeles','WV':'America/New_York',
    'WI':'America/Chicago','WY':'America/Denver','DC':'America/New_York',
}

# ── Email parser ──────────────────────────────────────────────────────────────
def parse_email(text: str) -> dict:
    """Parse the cobblights.pro/onboarding email into a dict."""
    data = {}

    def section(name):
        m = re.search(rf'---\s*{re.escape(name)}\s*---\n(.*?)(?=\n---|\Z)', text,
                      re.IGNORECASE | re.DOTALL)
        return m.group(1).strip() if m else ''

    def field(block, key):
        m = re.search(rf'^{re.escape(key)}\s*:\s*(.+)$', block, re.MULTILINE | re.IGNORECASE)
        return m.group(1).strip() if m else ''

    contact = section('CONTACT INFO')
    data['full_name']    = field(contact, 'Name')
    data['email']        = field(contact, 'Email')
    data['phone']        = field(contact, 'Phone')
    data['address']      = field(contact, 'Address')

    # Parse city and state from address
    # Format: "123 Street, City, ST ZIP, Country"
    addr_parts = [p.strip() for p in data['address'].split(',')]
    data['city']  = addr_parts[1] if len(addr_parts) > 1 else ''
    # State is usually "ST ZIP" — take just the state abbreviation
    state_zip = addr_parts[2].strip() if len(addr_parts) > 2 else ''
    data['state'] = state_zip.split()[0].upper() if state_zip else ''

    services = section('HOME SERVICES')
    data['electricity'] = field(services, 'Electricity')
    data['internet']    = field(services, 'Internet')
    data['gas']         = field(services, 'Gas')
    data['water']       = field(services, 'Water')
    data['trash']       = field(services, 'Trash')
    data['other']       = field(services, 'Other')

    wg = section('WIREGUARD DEVICES')
    data['wg_count']   = field(wg, 'Devices')
    # Device names: lines after "Names:" that aren't key:value
    names_match = re.search(r'Names\s*:\s*(.*)', wg, re.IGNORECASE | re.DOTALL)
    if names_match:
        raw = names_match.group(1).strip()
        data['wg_devices'] = [l.strip() for l in raw.splitlines() if l.strip()]
    else:
        data['wg_devices'] = []

    smart = section('SMART HOME')
    data['smart_devices'] = field(smart, 'Devices')
    data['smart_notes']   = field(smart, 'Notes')

    goals = section('GOALS')
    data['goals'] = goals.strip()

    return data

# ── Geocoding via Nominatim ───────────────────────────────────────────────────
def geocode(address: str) -> tuple[str, str]:
    """Return (lat, lon) from address using Nominatim. Returns ('', '') on failure."""
    try:
        encoded = req.quote(address)
        url = f"https://nominatim.openstreetmap.org/search?q={encoded}&format=json&limit=1"
        r = req.Request(url, headers={'User-Agent': 'ElectricalMasters-HCC/1.0'})
        with req.urlopen(r, timeout=8) as resp:
            results = json.loads(resp.read())
        if results:
            return results[0]['lat'][:9], results[0]['lon'][:10]
    except Exception:
        pass
    return '', ''

# ── Password generation ───────────────────────────────────────────────────────
def gen_password(length=20) -> str:
    chars = string.ascii_letters + string.digits
    return ''.join(secrets.choice(chars) for _ in range(length))

def gen_token(length=32) -> str:
    return secrets.token_urlsafe(length)

def gen_wgeasy_hash(password: str) -> str:
    """Try to generate bcrypt hash for wg-easy using docker or bcrypt lib."""
    try:
        import bcrypt
        h = bcrypt.hashpw(password.encode(), bcrypt.gensalt(rounds=10)).decode()
        return h
    except ImportError:
        pass
    try:
        result = subprocess.run(
            ['docker', 'run', '--rm', 'ghcr.io/wg-easy/wg-easy', 'wgpw', password],
            capture_output=True, text=True, timeout=30
        )
        m = re.search(r'\$2[aby]\$\S+', result.stdout)
        if m: return m.group()
    except Exception:
        pass
    return f'GENERATE_MANUALLY: docker run --rm ghcr.io/wg-easy/wg-easy wgpw {password}'

# ── SSH config ────────────────────────────────────────────────────────────────
def update_ssh_config(client_lower: str, ssh_user: str, dev_ip: str, client_ip: str):
    ssh_config = Path.home() / '.ssh' / 'config'
    marker = f'Host {client_lower}-local'
    if ssh_config.exists() and marker in ssh_config.read_text():
        warn(f"SSH alias '{client_lower}-local' ya existe en ~/.ssh/config — sin cambios")
        return

    entry = f"""
# ── {client_lower.title()} Home ─────────────────────────────────
Host {client_lower}-local
    HostName {dev_ip}
    User {ssh_user}
    IdentityFile ~/.ssh/claude_agent

Host {client_lower}-remote
    HostName {client_ip or dev_ip}
    User {ssh_user}
    IdentityFile ~/.ssh/claude_agent
"""
    with open(ssh_config, 'a') as f:
        f.write(entry)
    ok(f"SSH config: agregados '{client_lower}-local' y '{client_lower}-remote'")
    if not client_ip:
        warn(f"  gupta-remote HostName = dev IP por ahora. Actualizar con IP real en instalación.")

# ── Template replacement ───────────────────────────────────────────────────────
TEXT_EXTS = {'.html','.conf','.yml','.yaml','.md','.env','.py','.sh','.json','.txt'}
SKIP_EXTS = {'.crt','.key','.pem','.png','.jpg','.jpeg','.gif','.ico','.bak','.db'}

def fill_template(dest: Path, replacements: dict):
    """Replace all tokens in all text files under dest."""
    changed = []
    for path in dest.rglob('*'):
        if path.is_dir(): continue
        if path.suffix in SKIP_EXTS: continue
        if path.suffix not in TEXT_EXTS and path.suffix != '': continue
        try:
            content = path.read_text(encoding='utf-8', errors='replace')
            new = content
            for old, new_val in replacements.items():
                new = new.replace(old, new_val)
            if new != content:
                path.write_text(new, encoding='utf-8')
                changed.append(path.relative_to(dest))
        except Exception:
            pass
    return changed

# ── memory.md generation ──────────────────────────────────────────────────────
def write_memory(dest: Path, data: dict, tokens: dict):
    wg_peer_rows = '\n'.join(
        f"| {name} | — | ⬜ pending |"
        for name in data.get('wg_devices', [])
    )
    if not wg_peer_rows:
        wg_peer_rows = "| EM-Alberto | MacBook | ✅ |"
    else:
        wg_peer_rows = "| EM-Alberto | MacBook | ✅ |\n" + wg_peer_rows

    services_rows = '\n'.join([
        f"| Electricity | {data.get('electricity','')} | |",
        f"| Internet    | {data.get('internet','')} | |",
        f"| Gas         | {data.get('gas','')} | |",
        f"| Water       | {data.get('water','')} | |",
        f"| Trash       | {data.get('trash','')} | |",
    ])
    if data.get('other'):
        services_rows += f"\n| Other | {data['other']} | |"

    content = f"""# {data['full_name']} — Project State

## Last Updated
{datetime.now().strftime('%Y-%m-%d')}

## Status
🟡 Dev setup — pre-installation

---

## Client Info
| Field | Value |
|-------|-------|
| Client Name | {data['full_name']} |
| Address | {data['address']} |
| Email | {data['email']} |
| Phone | {data['phone']} |
| Network (dev) | {tokens['SERVER_IP']} |
| Network (client) | TBD — fill after installation |
| Domain | {tokens['CLIENT_DUCKDNS']}.duckdns.org |

## Server Specs
| Field | Value |
|-------|-------|
| Hostname | h{tokens['CLIENT_LOWER']} |
| Username | ha_{tokens['CLIENT_LOWER']} |
| Static IP (dev) | {tokens['SERVER_IP']} |
| Static IP (client) | TBD |
| Gateway (dev) | {tokens['SERVER_IP'].rsplit('.',1)[0]}.1 |

## SSH Access
```bash
ssh {tokens['CLIENT_LOWER']}-local   # dev network
ssh {tokens['CLIENT_LOWER']}-remote  # via WireGuard (post-installation)
```

## Services
| Service | Port | Status |
|---------|------|--------|
| Homepage | 80 | ⬜ |
| Home Assistant | 8123 | ⬜ |
| Nextcloud | 8090 | ⬜ |
| WireGuard | 51821 | ⬜ |
| Vaultwarden | 8888 | ⬜ |
| AdGuard | 80 | ⬜ |
| Status API | 8081 | ⬜ |

## Home Services & Utilities
| Service | Provider | URL |
|---------|----------|-----|
{services_rows}

## Smart Home
- Devices: {data.get('smart_devices', 'TBD')}
- Notes: {data.get('smart_notes', '')}
- Goals: {data.get('goals', '')}

## WireGuard Peers
| Peer | Device | Status |
|------|--------|--------|
{wg_peer_rows}

## Checklist — Installation Day
- [ ] Formulario de servicios completado
- [ ] configure.py corrido en red del cliente
- [ ] IP estática confirmada
- [ ] Puerto 51820/udp abierto en router
- [ ] DNS del router → servidor
- [ ] Cuenta Vaultwarden creada ({data['email']})
- [ ] WireGuard instalado en dispositivos del cliente
- [ ] QR codes escaneados
- [ ] Homepage funciona en todos los dispositivos
- [ ] Passwords HA cambiados (no dejar 123456)
- [ ] GATE: VPN desde datos móviles antes de salir

## Credentials (en .env.local)
| Service | Username | Notes |
|---------|----------|-------|
| Ubuntu SSH | ha_{tokens['CLIENT_LOWER']} | ~/.ssh/claude_agent |
| HA Production | {tokens['CLIENT_LOWER']} | ver credentials.md |
| Nextcloud admin | em_admin | ver credentials.md |
| AdGuard | admin | ver credentials.md |
| wg-easy | (hash) | ver credentials.md |
| Vaultwarden admin | (token) | ver credentials.md |
"""
    (dest / 'memory.md').write_text(content, encoding='utf-8')

# ── Main ──────────────────────────────────────────────────────────────────────
def main():
    dry_run = '--dry-run' in sys.argv

    print(f"\n{B}{C}  {'═'*54}")
    print("  New Client Setup — Home Command Center")
    if dry_run: print(f"  {Y}  DRY-RUN — sin escritura{X}{B}{C}")
    print(f"  {'═'*54}{X}\n")

    # ── STEP 1: Parse onboarding email ────────────────────────────
    sec("PASO 1 — Email de onboarding")
    print(f"  {D}Pega el email de cobblights.pro/onboarding.")
    print(f"  Cuando termines, escribe una línea con solo: END{X}\n")

    lines = []
    try:
        while True:
            line = input()
            if line.strip().upper() == 'END':
                break
            lines.append(line)
    except EOFError:
        pass
    email_text = '\n'.join(lines)

    if not email_text.strip():
        err("No se ingresó contenido del email.")
        sys.exit(1)

    data = parse_email(email_text)

    # ── STEP 2: Show parsed + ask for missing ─────────────────────
    sec("PASO 2 — Datos parseados del email")

    # Full name → last name
    name_parts = data['full_name'].split()
    last_name   = name_parts[-1] if name_parts else ''
    first_name  = name_parts[0] if name_parts else ''

    print(f"\n  {B}Cliente:{X}")
    print(f"  {G}●{X} Nombre completo : {data['full_name'] or R+'FALTA'+X}")
    print(f"  {G}●{X} Email           : {data['email'] or R+'FALTA'+X}")
    print(f"  {G}●{X} Teléfono        : {data['phone'] or R+'FALTA'+X}")
    print(f"  {G}●{X} Dirección       : {data['address'] or R+'FALTA'+X}")
    print(f"  {G}●{X} Ciudad          : {data['city'] or R+'FALTA'+X}")
    print(f"  {G}●{X} Estado          : {data['state'] or R+'FALTA'+X}")
    print(f"  {G}●{X} Dispositivos VPN: {', '.join(data['wg_devices']) or '(ninguno)'}")
    print(f"  {G}●{X} Smart home      : {data['smart_devices'] or '(ninguno)'}")

    # Geocoding
    print()
    info("Geocodificando dirección...")
    lat, lon = geocode(data['address']) if data['address'] else ('', '')
    if lat:
        print(f"  {G}●{X} Lat/Lon : {lat}, {lon}")
        confirm_geo = ask("¿Coordenadas correctas? (s/n)", default='s', required=False) or 's'
        if confirm_geo.lower() != 's':
            lat = ask("Latitud  (ej: 33.899973)")
            lon = ask("Longitud (ej: -84.420532)")
    else:
        warn("Geocoding falló — ingresar manualmente")
        lat = ask("Latitud  (ej: 33.899973)")
        lon = ask("Longitud (ej: -84.420532)")

    # Timezone
    tz = STATE_TZ.get(data['state'].upper(), 'America/New_York')
    print(f"\n  {G}●{X} Timezone derivada: {tz}")
    tz = ask("Timezone", default=tz)

    # Network
    print()
    client_lower  = last_name.lower()
    duckdns_sub   = ask("DuckDNS subdomain", default=f"h{client_lower}")
    dev_ip        = ask("Dev IP del servidor", default=DEV_IP_DEFAULT)
    client_ip     = ask("IP del cliente (si ya la sabes)", default='', required=False)

    # ── STEP 3: Safety checks ─────────────────────────────────────
    sec("PASO 3 — Verificaciones de seguridad")

    dest = DIR / f"{client_lower}-home"
    if dest.exists():
        err(f"'{client_lower}-home' ya existe. Aborta para no sobreescribir trabajo existente.")
        sys.exit(1)
    ok(f"Folder '{client_lower}-home' libre")

    # Ping dev IP
    ping = subprocess.run(['ping', '-c', '1', '-W', '1', dev_ip],
                          capture_output=True)
    if ping.returncode == 0:
        warn(f"Dev IP {dev_ip} ya responde en tu red — considera usar otra IP")
        confirm_ip = ask("¿Continuar de todas formas?", default='s', required=False) or 's'
        if confirm_ip.lower() != 's':
            dev_ip = ask("Dev IP alternativa")
    else:
        ok(f"Dev IP {dev_ip} disponible")

    # ── STEP 4: Generate secrets ──────────────────────────────────
    sec("PASO 4 — Generando credenciales")

    nc_admin_pass  = gen_password(20)
    nc_db_pass     = gen_password(20)
    nc_root_pass   = gen_password(20)
    vw_token       = gen_token(24)
    smtp_pass      = ''   # reuse from cobblights SMTP — ask
    wg_pass        = gen_password(16)

    print(f"  {D}Generando hash bcrypt para wg-easy (puede tardar)...{X}")
    wg_hash = gen_wgeasy_hash(wg_pass)

    ok("Passwords generados")
    if 'GENERATE_MANUALLY' in wg_hash:
        warn("bcrypt hash no generado automáticamente")
        warn(f"  Correr después: docker run --rm ghcr.io/wg-easy/wg-easy wgpw {wg_pass}")

    smtp_pass = ask("SMTP password (Hostinger → alberto.matamoros@cobblights.pro)",
                    required=False)

    # ── STEP 5: Confirm before writing ───────────────────────────
    sec("PASO 5 — Resumen antes de crear")
    print(f"""
  Cliente       : {data['full_name']}
  Folder        : Clients/{client_lower}-home/
  DuckDNS       : {duckdns_sub}.duckdns.org
  Dev IP        : {dev_ip}
  Client IP     : {client_ip or '(definir en instalación)'}
  Lat/Lon       : {lat}, {lon}
  Timezone      : {tz}
  WG devices    : {', '.join(data['wg_devices']) or 'ninguno'}
""")

    if dry_run:
        warn("DRY-RUN — no se creó nada.")
        sys.exit(0)

    confirm = ask("¿Crear cliente?", default='s', required=False) or 's'
    if confirm.lower() not in ('s','si','sí','y','yes'):
        warn("Cancelado.")
        sys.exit(0)

    # ── STEP 6: Copy template and fill tokens ─────────────────────
    sec("PASO 6 — Creando estructura del cliente")

    shutil.copytree(TEMPLATE, dest)
    ok(f"Template copiado → {dest.name}/")

    ssh_user = f"ha_{client_lower}"

    tokens = {
        'CLIENT_LOWER'   : client_lower,
        'CLIENT_NAME'    : last_name.title(),
        'CLIENT_FULL_NAME': data['full_name'],
        'CLIENT.home'    : f"{client_lower}.home",
        'CLIENT_CITY'    : data['city'],
        'CLIENT_STATE'   : data['state'],
        'SERVER_IP'      : dev_ip,
        'CLIENT_LAT'     : lat,
        'CLIENT_LON'     : lon,
        'CLIENT_TZ'      : tz,
        'CLIENT_DUCKDNS' : duckdns_sub,
        'CLIENT_DOMAIN'  : f"{client_lower}.home",
    }

    changed = fill_template(dest, tokens)
    ok(f"Tokens reemplazados en {len(changed)} archivo(s)")

    # ── STEP 7: Write .env.local ──────────────────────────────────
    env_example = dest / '.env.example'
    env_local   = dest / '.env.local'

    env_content = env_example.read_text(encoding='utf-8') if env_example.exists() else ''
    secret_subs = {
        'GENERATE_STRONG_PASSWORD'              : nc_admin_pass,   # first occurrence = admin
        'GENERATE_STRONG_PASSWORD'              : nc_db_pass,
        'GENERATE_WITH: openssl rand -base64 32': vw_token,
        'GENERATE_WITH: docker run ghcr.io/wg-easy/wg-easy wgpw YOUR_PASSWORD': wg_hash,
        'YOUR_DUCKDNS_TOKEN'                    : '*** FILL_IN_DUCKDNS_TOKEN ***',
    }
    # More precise replacements for NC passwords
    env_content = env_content.replace('NC_ADMIN_PASSWORD=GENERATE_STRONG_PASSWORD',
                                      f'NC_ADMIN_PASSWORD={nc_admin_pass}')
    env_content = env_content.replace('NC_DB_PASSWORD=GENERATE_STRONG_PASSWORD',
                                      f'NC_DB_PASSWORD={nc_db_pass}')
    env_content = env_content.replace('NC_DB_ROOT_PASSWORD=GENERATE_STRONG_PASSWORD',
                                      f'NC_DB_ROOT_PASSWORD={nc_root_pass}')
    env_content = env_content.replace('VW_ADMIN_TOKEN=GENERATE_WITH: openssl rand -base64 32',
                                      f'VW_ADMIN_TOKEN={vw_token}')
    env_content = env_content.replace(
        'WG_PASSWORD_HASH=GENERATE_WITH: docker run ghcr.io/wg-easy/wg-easy wgpw YOUR_PASSWORD',
        f'WG_PASSWORD_HASH={wg_hash}')
    if smtp_pass:
        env_content += f'\nVW_SMTP_PASSWORD={smtp_pass}'
    env_content += f'\nWG_ALLOWED_IPS=10.8.0.0/24,{dev_ip.rsplit(".",1)[0]}.0/24,172.18.0.1/32'

    env_local.write_text(env_content, encoding='utf-8')
    ok(".env.local creado con credenciales")

    # ── STEP 8: Write credentials.md ──────────────────────────────
    creds = dest / 'credentials.md'
    creds.write_text(f"""# {data['full_name']} — Credenciales

> ⚠️ Solo para uso interno de Electrical Masters

## Nextcloud
| Usuario | Password | Rol |
|---------|----------|-----|
| em_admin | {nc_admin_pass} | Admin (Alberto) |
| {client_lower} | 123456 — cambiar | Regular |

## Vaultwarden
| Campo | Valor |
|-------|-------|
| Admin token | {vw_token} |
| URL | https://vault.h{client_lower}.duckdns.org |

## wg-easy
| Campo | Valor |
|-------|-------|
| Password | {wg_pass} |
| Hash | {wg_hash[:40]}... |

## Database
| Campo | Valor |
|-------|-------|
| NC_DB_PASSWORD | {nc_db_pass} |
| NC_DB_ROOT_PASSWORD | {nc_root_pass} |

## HA Users (temporales — cambiar en instalación)
| Usuario | Password |
|---------|----------|
| em_admin | (generar en HA UI) |
| {client_lower} | 123456 |
""", encoding='utf-8')
    ok("credentials.md creado")

    # ── STEP 9: Copy configure.py from template ───────────────────
    configure_src = TEMPLATE / 'configure.py'
    configure_dst = dest / 'configure.py'
    if configure_src.exists():
        shutil.copy(configure_src, configure_dst)
        ok("configure.py copiado al cliente")
    else:
        warn("configure.py no encontrado en _template/ — agrégalo manualmente")

    # ── STEP 10: Write memory.md ───────────────────────────────────
    write_memory(dest, data, {**tokens, 'CLIENT_DUCKDNS': duckdns_sub})
    ok("memory.md generado")

    # ── STEP 11: SSH config ────────────────────────────────────────
    update_ssh_config(client_lower, ssh_user, dev_ip, client_ip)

    # ── Done ──────────────────────────────────────────────────────
    print(f"\n{B}{G}  {'═'*54}")
    print(f"  ✓ Cliente creado: {client_lower}-home/")
    print(f"  {'═'*54}{X}\n")
    print(f"  {B}Next steps:{X}")
    print(f"  {D}1. Copiar SSH key al server:{X}")
    print(f"     ssh-copy-id -i ~/.ssh/claude_agent.pub {ssh_user}@{dev_ip}")
    print(f"  {D}2. Conectar y levantar el stack:{X}")
    print(f"     ssh {client_lower}-local")
    print(f"     cd ~/ha-project && docker compose --env-file .env.local up -d")
    print(f"  {D}3. Completar DuckDNS token en .env.local{X}")
    if 'GENERATE_MANUALLY' in wg_hash:
        print(f"  {D}4. Generar hash wg-easy:{X}")
        print(f"     docker run --rm ghcr.io/wg-easy/wg-easy wgpw {wg_pass}")
        print(f"     → reemplazar WG_PASSWORD_HASH en .env.local")
    print()

if __name__ == '__main__':
    main()
