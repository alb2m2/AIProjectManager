#!/bin/bash
# ============================================================
# setup-server.sh — Electrical Masters Home Command Center
# Correr una sola vez en el servidor: bash setup-server.sh
# Server: 192.168.1.200  User: amatamoros
# ============================================================

set -e
GREEN='\033[0;32m'; YELLOW='\033[1;33m'; NC='\033[0m'
ok()   { echo -e "${GREEN}✓  $1${NC}"; }
warn() { echo -e "${YELLOW}⚠  $1${NC}"; }
step() { echo -e "\n${GREEN}━━━ $1 ━━━${NC}"; }

# ── 1. IP estática ────────────────────────────────────────
step "IP estática (Netplan)"
NETPLAN=/etc/netplan/50-cloud-init.yaml
sudo tee $NETPLAN > /dev/null << 'YAML'
network:
  version: 2
  ethernets:
    enp6s0:
      dhcp4: false
      addresses:
        - 192.168.1.200/24
      routes:
        - to: default
          via: 192.168.1.1
      nameservers:
        addresses:
          - 1.1.1.1
          - 8.8.8.8
YAML
sudo chmod 600 $NETPLAN
sudo netplan apply
ok "IP estática 192.168.1.200 aplicada (enp6s0)"

# ── 2. Hostname ───────────────────────────────────────────
step "Hostname"
sudo hostnamectl set-hostname hmatamoros
echo "127.0.0.1 hmatamoros" | sudo tee -a /etc/hosts
ok "Hostname: hmatamoros"

# ── 3. Paquetes base ──────────────────────────────────────
step "Paquetes base"
sudo apt-get update -q
sudo apt-get install -y -q \
    curl ca-certificates gnupg lsb-release \
    neofetch figlet toilet \
    ufw git nano
ok "Paquetes instalados"

# ── 4. Docker ─────────────────────────────────────────────
step "Docker Engine"
if command -v docker &>/dev/null; then
    warn "Docker ya instalado: $(docker --version)"
else
    curl -fsSL https://download.docker.com/linux/ubuntu/gpg \
        | sudo gpg --dearmor -o /etc/apt/keyrings/docker.gpg
    echo \
        "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] \
        https://download.docker.com/linux/ubuntu \
        $(lsb_release -cs) stable" \
        | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null
    sudo apt-get update -q
    sudo apt-get install -y -q docker-ce docker-ce-cli containerd.io docker-compose-plugin
    ok "Docker instalado"
fi
sudo usermod -aG docker amatamoros
ok "amatamoros agregado al grupo docker"

# ── 5. Deshabilitar systemd-resolved (conflicto puerto 53) ──
step "Liberar puerto 53 para AdGuard"
sudo systemctl disable systemd-resolved
sudo systemctl stop systemd-resolved
echo "nameserver 1.1.1.1" | sudo tee /etc/resolv.conf
ok "systemd-resolved desactivado"

# ── 6. Directorios de datos ───────────────────────────────
step "Directorios de datos"
sudo mkdir -p /mnt/nextcloud/{data,db,ha-media,backups/ha}
sudo chown -R 1000:1000 /mnt/nextcloud
ok "Directorios /mnt/nextcloud creados"

# ── 7. UFW Firewall ───────────────────────────────────────
step "Firewall UFW"
sudo ufw --force reset
sudo ufw default deny incoming
sudo ufw default allow outgoing
sudo ufw allow ssh
sudo ufw allow 80/tcp        # Homepage HTTP
sudo ufw allow 443/tcp       # Homepage HTTPS
sudo ufw allow 51820/udp     # WireGuard VPN
sudo ufw allow 51821/tcp     # wg-easy UI
sudo ufw allow 3000/tcp      # AdGuard UI inicial
sudo ufw allow 8123/tcp      # Home Assistant
sudo ufw allow 8124/tcp      # HA Testing
sudo ufw allow 8081/tcp      # Status API
sudo ufw allow 8090/tcp      # Nextcloud
sudo ufw allow 8888/tcp      # Vaultwarden
sudo ufw allow 9000/tcp      # Portainer
sudo ufw --force enable
ok "UFW configurado"

# ── 8. Auto-login ─────────────────────────────────────────
step "Auto-login en TTY1"
sudo mkdir -p /etc/systemd/system/getty@tty1.service.d/
sudo tee /etc/systemd/system/getty@tty1.service.d/autologin.conf > /dev/null << 'UNIT'
[Service]
ExecStart=
ExecStart=-/sbin/agetty --autologin amatamoros --noclear %I $TERM
UNIT
sudo systemctl daemon-reload
ok "Auto-login configurado para amatamoros"

# ── 9. .bashrc welcome screen ─────────────────────────────
step "Welcome screen"
cp ~/ha-project/foxhound.txt ~/foxhound.txt 2>/dev/null || true
cat >> ~/.bashrc << 'BASH'

if [ -z "$TMUX" ]; then
  if [ -f ~/foxhound.txt ]; then
    printf '\033[38;2;197;99;10m'
    cat ~/foxhound.txt
    printf '\033[0m'
  fi
  echo ""
  neofetch
  echo "================================"
  echo " Server IP : $(hostname -I | awk '{print $1}')"
  echo " Gateway   : $(ip route | grep default | awk '{print $3}')"
  echo " Hostname  : $(hostname)"
  echo " Uptime    : $(uptime -p)"
  echo "================================"
fi
BASH
ok ".bashrc actualizado con foxhound"

# ── 10. WG hash ───────────────────────────────────────────
step "Generar WireGuard password hash"
echo ""
warn "ACCIÓN REQUERIDA: genera el hash para wg-easy y agrégalo a .env.local"
echo ""
echo "  Corre esto DESPUÉS de hacer logout/login (para que docker funcione sin sudo):"
echo ""
echo "  docker run --rm ghcr.io/wg-easy/wg-easy wgpw TU_PASSWORD_WG"
echo ""
echo "  Luego en .env.local reemplaza:"
echo "  WG_PASSWORD_HASH=GENERATE_MANUALLY_...  →  WG_PASSWORD_HASH=\$2a\$10\$..."
echo ""

# ── Done ──────────────────────────────────────────────────
echo ""
echo -e "${GREEN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${GREEN}  ✓ Setup completo. Pasos siguientes:${NC}"
echo ""
echo "  1. Hacer logout y login (para activar grupo docker)"
echo "  2. Generar WG hash (ver arriba)"
echo "  3. Copiar ha-project desde Mac:"
echo "     scp -r matamoros-home/ amatamoros@192.168.1.200:~/ha-project"
echo "  4. Levantar stack:"
echo "     cd ~/ha-project && docker compose --env-file .env.local up -d"
echo -e "${GREEN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
