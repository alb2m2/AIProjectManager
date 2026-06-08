#!/usr/bin/env python3
"""
configure.py — Network Variable Configurator
Home Command Center · Electrical Masters

PURPOSE
  After building and testing a server on the dev network, run this tool
  before or after moving it to the client's final network. It scans every
  local config file and replaces stale/dev values with the definitive
  production values — consistently, across the entire project.

  No SSH. No remote commands. Local files only.
  Shows a colored diff before touching anything.

USAGE
  python3 configure.py                  # interactive — detects what it can
  python3 configure.py --dry-run        # show diff only, write nothing
  python3 configure.py --show           # list all files that would be affected
"""

import sys, re, os, shutil
from pathlib import Path
from datetime import datetime

# ── Terminal colors ────────────────────────────────────────────────────────────
G, R, Y, C, B, D, X = '\033[92m', '\033[91m', '\033[93m', '\033[96m', '\033[1m', '\033[2m', '\033[0m'

def added(s):   return f"{G}+ {s}{X}"
def removed(s): return f"{R}- {s}{X}"
def hdr(s):     return f"{B}{C}{s}{X}"
def note(s):    return f"  {D}{s}{X}"
def warn(s):    print(f"  {Y}⚠  {s}{X}")
def ok(s):      print(f"  {G}✓  {s}{X}")
def err(s):     print(f"  {R}✗  {s}{X}")
def ask(prompt, default=None):
    hint = f" [{default}]" if default else ""
    val = input(f"  {B}{prompt}{hint}: {X}").strip()
    return val if val else default

# ── Files to scan ─────────────────────────────────────────────────────────────
# Extensions that are text and may contain network values
TEXT_EXTS = {'.yml', '.yaml', '.conf', '.env', '.md', '.py', '.html',
             '.json', '.txt', '.sh', '.ini', '.toml'}

# Never touch these (binaries, secrets, archives, other clients)
SKIP_DIRS  = {'_archive_Server Agent', '_archive', '.git', '__pycache__',
              'node_modules', 'barahona-home', '_template', 'marketing',
              'client-docs', 'wg-easy'}
SKIP_FILES = {'.DS_Store', 'configure.py', 'migrate.py'}
SKIP_EXTS  = {'.crt', '.key', '.pem', '.png', '.jpg', '.jpeg', '.gif',
              '.ico', '.woff', '.woff2', '.ttf', '.bak', '.db', '.sqlite'}

# ── Derive substitution rules from a network profile ──────────────────────────

def build_rules(old_ip, new_ip):
    """
    Build ordered substitution rules from old → new network values.
    Each rule is (old_string, new_string, label).
    Order matters — more specific patterns first.
    """
    # Derive subnet and gateway from IPs (assume /24, gateway = .1)
    def subnet(ip):
        parts = ip.rsplit('.', 1)
        return f"{parts[0]}.0/24"

    def gateway(ip):
        parts = ip.rsplit('.', 1)
        return f"{parts[0]}.1"

    old_subnet  = subnet(old_ip)
    new_subnet  = subnet(new_ip)
    old_gateway = gateway(old_ip)
    new_gateway = gateway(new_ip)
    old_prefix  = old_ip.rsplit('.', 1)[0]  # e.g. 192.168.1

    rules = []

    # WireGuard AllowedIPs — replace subnet within the full string
    wg_old = f"10.8.0.0/24,{old_subnet},172.18.0.1/32"
    wg_new = f"10.8.0.0/24,{new_subnet},172.18.0.1/32"
    rules.append((wg_old, wg_new, "WireGuard AllowedIPs"))

    # Full IP → new IP (most specific first)
    rules.append((old_ip, new_ip, "Server IP"))

    # Subnet (only if subnets differ)
    if old_subnet != new_subnet:
        rules.append((old_subnet, new_subnet, "Subnet"))

    # Gateway (only if gateways differ)
    if old_gateway != new_gateway:
        rules.append((old_gateway, new_gateway, "Gateway"))

    # Common placeholder patterns for "client IP" → new IP
    placeholder_ips = [
        '10.0.x.x', '10.0.x.65', '10.0.1.65', '10.0.0.65',
    ]
    for ph in placeholder_ips:
        rules.append((ph, new_ip, f"Placeholder '{ph}'"))

    # Common placeholder subnets → new subnet
    placeholder_subnets = [
        '10.0.x.0/24', '10.0.0.0/24', '10.0.1.0/24',
    ]
    for ph in placeholder_subnets:
        rules.append((ph, new_subnet, f"Placeholder subnet '{ph}'"))

    # SSH config: gupta-remote HostName (handled as a plain string)
    rules.append((f"10.0.x.65", new_ip, "SSH gupta-remote hostname"))

    return rules


# ── File collection ────────────────────────────────────────────────────────────

def collect_files(root: Path):
    """Walk root, return all text files that should be scanned."""
    files = []
    for path in root.rglob('*'):
        if path.is_dir(): continue
        if any(skip in path.parts for skip in SKIP_DIRS): continue
        if path.name in SKIP_FILES: continue
        if path.suffix in SKIP_EXTS: continue
        if path.suffix not in TEXT_EXTS and not path.suffix == '': continue
        files.append(path)

    # Also scan SSH config (outside project)
    ssh_config = Path.home() / '.ssh' / 'config'
    if ssh_config.exists():
        files.append(ssh_config)

    # Also scan top-level CLAUDE.md files
    project_root = root.parent.parent  # AI Solutions/
    for extra in ['CLAUDE.md', 'Clients/CLAUDE.md', 'Clients/gupta-home/memory.md']:
        p = project_root / extra
        if p.exists() and p not in files:
            files.append(p)

    return sorted(files)


# ── Apply rules to a single file ──────────────────────────────────────────────

def process_file(path: Path, rules: list[tuple]) -> list[tuple]:
    """
    Apply all substitution rules to a file.
    Returns list of (line_number, old_line, new_line) for changed lines.
    """
    try:
        original = path.read_text(encoding='utf-8', errors='replace')
    except Exception:
        return []

    changes = []
    lines = original.splitlines(keepends=True)
    new_lines = []

    for i, line in enumerate(lines, 1):
        new_line = line
        for old, new, _ in rules:
            if old in new_line:
                new_line = new_line.replace(old, new)
        if new_line != line:
            changes.append((i, line.rstrip('\n'), new_line.rstrip('\n')))
        new_lines.append(new_line)

    return changes, ''.join(new_lines)


# ── Display diff ───────────────────────────────────────────────────────────────

def show_diff(path: Path, changes: list, root: Path):
    """Print a readable diff for one file."""
    try:
        rel = path.relative_to(root.parent.parent)
    except ValueError:
        rel = path
    print(f"\n{hdr(str(rel))}")
    for lineno, old, new in changes:
        print(f"  {D}:{lineno}{X}")
        print(f"  {removed(old)}")
        print(f"  {added(new)}")


# ── Main ───────────────────────────────────────────────────────────────────────

def main():
    dry_run  = '--dry-run' in sys.argv or '-n' in sys.argv
    show_only = '--show' in sys.argv

    root = Path(__file__).parent  # Clients/gupta-home/

    print(f"\n{B}{C}  {'═'*54}")
    print("  Network Configurator — Home Command Center")
    if dry_run:   print(f"  {Y}  DRY-RUN — no se escribe nada{X}{B}{C}")
    print(f"  {'═'*54}{X}\n")

    # ── Step 1: Get old → new IP mapping ──────────────────────────
    print(f"{B}  Red de origen (dev){X}")

    # Try to detect old IP from memory.md / docker-compose
    old_ip_guess = None
    for f in [root / 'memory.md', root / 'docker-compose.yml']:
        if f.exists():
            m = re.search(r'192\.168\.\d+\.\d+', f.read_text())
            if m:
                old_ip_guess = m.group()
                break

    old_ip = ask("IP del servidor en la red de origen (dev)", default=old_ip_guess)
    if not old_ip:
        err("IP de origen requerida.")
        sys.exit(1)

    print(f"\n{B}  Red destino (producción){X}")
    new_ip = ask("IP del servidor en la red destino (producción)")
    if not new_ip:
        err("IP de destino requerida.")
        sys.exit(1)

    if old_ip == new_ip:
        warn("Las IPs son iguales — nada que cambiar.")
        sys.exit(0)

    rules = build_rules(old_ip, new_ip)

    # ── Step 2: Show what rules will be applied ────────────────────
    old_subnet  = f"{old_ip.rsplit('.', 1)[0]}.0/24"
    new_subnet  = f"{new_ip.rsplit('.', 1)[0]}.0/24"
    old_gateway = f"{old_ip.rsplit('.', 1)[0]}.1"
    new_gateway = f"{new_ip.rsplit('.', 1)[0]}.1"

    print(f"\n{B}  Sustituciones derivadas:{X}")
    print(note(f"  {old_ip:<22} → {new_ip}"))
    print(note(f"  {old_subnet:<22} → {new_subnet}"))
    if old_gateway != new_gateway:
        print(note(f"  {old_gateway:<22} → {new_gateway}"))
    print(note(f"  placeholders (10.0.x.x, etc.) → {new_ip}"))

    # ── Step 3: Collect and scan files ────────────────────────────
    print(f"\n{B}  Escaneando archivos...{X}")
    files = collect_files(root)

    affected = []
    for path in files:
        changes, new_content = process_file(path, rules)
        if changes:
            affected.append((path, changes, new_content))

    if not affected:
        ok(f"Sin cambios — todo ya está en {new_ip}")
        sys.exit(0)

    total_changes = sum(len(c) for _, c, _ in affected)
    print(f"\n  {Y}{len(affected)} archivo(s) con {total_changes} línea(s) a modificar:{X}\n")

    # ── Step 4: Show diff ──────────────────────────────────────────
    for path, changes, _ in affected:
        show_diff(path, changes, root)

    if show_only:
        print()
        warn("--show: no se aplicó nada.")
        sys.exit(0)

    # ── Step 5: Confirm and apply ──────────────────────────────────
    print()
    if dry_run:
        warn("DRY-RUN — no se escribió nada.")
        sys.exit(0)

    confirm = ask(f"\n  ¿Aplicar {total_changes} cambio(s) en {len(affected)} archivo(s)?",
                  default='s')
    if confirm.lower() not in ('s', 'si', 'sí', 'y', 'yes'):
        warn("Cancelado.")
        sys.exit(0)

    # Backup + write
    backup_dir = root / f'.configure-backup-{datetime.now().strftime("%Y%m%d_%H%M%S")}'
    backup_dir.mkdir()

    applied = 0
    for path, changes, new_content in affected:
        try:
            # Backup original
            rel_name = str(path).replace('/', '_').replace(' ', '_')
            shutil.copy2(path, backup_dir / rel_name[-80:])
            # Write new content
            path.write_text(new_content, encoding='utf-8')
            ok(f"{path.name}  ({len(changes)} línea(s))")
            applied += 1
        except Exception as e:
            err(f"{path.name}: {e}")

    print(f"\n  {G}{B}✓ {applied} archivo(s) actualizados.{X}")
    print(note(f"  Backup guardado en: {backup_dir.name}/\n"))


if __name__ == '__main__':
    main()
