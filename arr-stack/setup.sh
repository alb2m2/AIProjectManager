#!/usr/bin/env bash
# setup.sh — arr-stack new server setup
# Run once on target server. Requires: docker, docker compose v2
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ENV_FILE="${SCRIPT_DIR}/.env"
TEMPLATE="${SCRIPT_DIR}/.env.template"

# ── helpers ──────────────────────────────────────────────────────────────────

ask() {
  local var="$1" prompt="$2" default="${3:-}"
  if [ -n "$default" ]; then
    read -rp "  ${prompt} [${default}]: " value
    echo "${value:-$default}"
  else
    read -rp "  ${prompt}: " value
    while [ -z "$value" ]; do
      echo "  (required)" >&2
      read -rp "  ${prompt}: " value
    done
    echo "$value"
  fi
}

set_env() {
  local key="$1" val="$2"
  if grep -q "^${key}=" "$ENV_FILE" 2>/dev/null; then
    sed -i "s|^${key}=.*|${key}=${val}|" "$ENV_FILE"
  else
    echo "${key}=${val}" >> "$ENV_FILE"
  fi
}

# ── preflight ────────────────────────────────────────────────────────────────

echo ""
echo "=========================================="
echo "  arr-stack setup"
echo "=========================================="
echo ""

if ! command -v docker &>/dev/null; then
  echo "ERROR: docker not found. Install Docker Engine first." >&2
  exit 1
fi

if ! docker compose version &>/dev/null; then
  echo "ERROR: docker compose v2 not found." >&2
  exit 1
fi

# ── .env generation ──────────────────────────────────────────────────────────

if [ -f "$ENV_FILE" ]; then
  echo "  .env already exists. Overwrite? (y/N): "
  read -r overwrite
  if [[ "${overwrite,,}" != "y" ]]; then
    echo "  Keeping existing .env. Proceeding to directory setup."
    source "$ENV_FILE"
    CREATE_DIRS=true
    START_STACK=true
    SKIP_ENV=true
  fi
fi

if [ "${SKIP_ENV:-false}" != "true" ]; then
  cp "$TEMPLATE" "$ENV_FILE"
  echo "SERVER IDENTITY"
  CLIENT_ID=$(ask CLIENT_ID "Short client identifier (e.g. gupta, smith)")
  SERVER_IP=$(ask SERVER_IP "Local IP of this server" "192.168.0.")
  TIMEZONE=$(ask TIMEZONE "Timezone" "America/New_York")
  PUID=$(id -u)
  PGID=$(id -g)

  echo ""
  echo "PATHS"
  CONFIG_BASE=$(ask CONFIG_BASE "Config base path (SSD recommended, no trailing slash)" "$(eval echo ~)/arr-project")
  MEDIA_PATH=$(ask MEDIA_PATH "Media root path (HDD/ZFS, no trailing slash)")
  DOWNLOADS_PATH=$(ask DOWNLOADS_PATH "Downloads path (HDD/ZFS, no trailing slash)" "${MEDIA_PATH}/downloads")

  echo ""
  echo "AIRVPN — WIREGUARD (generate at airvpn.org/client → Config Generator)"
  GLUETUN_WG_PRIVATE_KEY=$(ask GLUETUN_WG_PRIVATE_KEY "WireGuard private key")
  GLUETUN_WG_PRESHARED_KEY=$(ask GLUETUN_WG_PRESHARED_KEY "WireGuard preshared key")
  GLUETUN_WG_ADDRESSES=$(ask GLUETUN_WG_ADDRESSES "WireGuard assigned address (e.g. 10.4.0.2/32)")
  GLUETUN_PORT_FORWARDED=$(ask GLUETUN_PORT_FORWARDED "Forwarded port from airvpn.org/client → Forwarded Ports")
  GLUETUN_SERVER_COUNTRIES=$(ask GLUETUN_SERVER_COUNTRIES "Server country" "United States")

  echo ""
  echo "JELLYFIN (for Jellyseerr)"
  echo "  Is Jellyfin already running on this server (HCC stack)? (Y/n): "
  read -r jf_exists
  if [[ "${jf_exists,,}" == "n" ]]; then
    JELLYFIN_URL="http://${SERVER_IP}:8096"
    echo "  Jellyfin section in docker-compose.yml is currently commented out."
    echo "  After setup, uncomment the jellyfin: block if you want it in this stack."
  else
    JELLYFIN_URL=$(ask JELLYFIN_URL "Jellyfin URL" "http://${SERVER_IP}:8096")
  fi
  JELLYFIN_API_KEY=$(ask JELLYFIN_API_KEY "Jellyfin API key (generate in Jellyfin Dashboard → API Keys → +)" "")

  echo ""
  echo "GPU TRANSCODING (optional)"
  GPU_DEVICE=$(ask GPU_DEVICE "GPU device path for Jellyfin VAAPI (leave empty to skip)" "")

  # Write all values
  for var in CLIENT_ID SERVER_IP TIMEZONE PUID PGID CONFIG_BASE MEDIA_PATH DOWNLOADS_PATH \
             GLUETUN_WG_PRIVATE_KEY GLUETUN_WG_PRESHARED_KEY GLUETUN_WG_ADDRESSES \
             GLUETUN_PORT_FORWARDED GLUETUN_SERVER_COUNTRIES JELLYFIN_URL JELLYFIN_API_KEY GPU_DEVICE; do
    set_env "$var" "${!var}"
  done

  echo ""
  echo "  .env written."
fi

# ── directory structure ───────────────────────────────────────────────────────

source "$ENV_FILE"

echo ""
echo "Creating directory structure..."

SERVICES=(qbittorrent prowlarr radarr sonarr lidarr bazarr jellyseerr)
for svc in "${SERVICES[@]}"; do
  mkdir -p "${CONFIG_BASE}/${svc}"
done

mkdir -p \
  "${MEDIA_PATH}/movies" \
  "${MEDIA_PATH}/shows" \
  "${MEDIA_PATH}/music" \
  "${DOWNLOADS_PATH}/incomplete" \
  "${DOWNLOADS_PATH}/complete/movies" \
  "${DOWNLOADS_PATH}/complete/tv" \
  "${DOWNLOADS_PATH}/complete/music"

chown -R "${PUID}:${PGID}" "${CONFIG_BASE}" "${MEDIA_PATH}" "${DOWNLOADS_PATH}" 2>/dev/null || true

echo "  Done."

# ── deploy ───────────────────────────────────────────────────────────────────

echo ""
echo "Deploy now? (Y/n): "
read -r deploy_now
if [[ "${deploy_now,,}" != "n" ]]; then
  cd "$SCRIPT_DIR"
  docker compose --env-file .env pull
  docker compose --env-file .env up -d gluetun
  echo ""
  echo "  Waiting 20s for gluetun to connect..."
  sleep 20
  VPN_IP=$(docker exec "${CLIENT_ID}-gluetun" wget -qO- https://ifconfig.me 2>/dev/null || echo "unknown")
  echo "  gluetun exit IP: ${VPN_IP}"
  if [ "$VPN_IP" = "unknown" ]; then
    echo "  WARNING: Could not verify VPN IP. Check gluetun logs before proceeding."
    echo "  docker logs ${CLIENT_ID}-gluetun"
    exit 1
  fi
  docker compose --env-file .env up -d
  echo ""
  echo "  All containers started."
fi

# ── summary ──────────────────────────────────────────────────────────────────

echo ""
echo "=========================================="
echo "  STACK RUNNING — next steps:"
echo "  See ROUTE_MAP.md for configuration order"
echo ""
echo "  qBittorrent : http://${SERVER_IP}:${PORT_QBITTORRENT:-8080}"
echo "  Prowlarr    : http://${SERVER_IP}:${PORT_PROWLARR:-9696}"
echo "  Radarr      : http://${SERVER_IP}:${PORT_RADARR:-7878}"
echo "  Sonarr      : http://${SERVER_IP}:${PORT_SONARR:-8989}"
echo "  Lidarr      : http://${SERVER_IP}:${PORT_LIDARR:-8686}"
echo "  Bazarr      : http://${SERVER_IP}:${PORT_BAZARR:-6767}"
echo "  Jellyseerr  : http://${SERVER_IP}:${PORT_JELLYSEERR:-5055}"
echo "=========================================="
echo ""
