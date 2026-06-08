#!/bin/bash
# ============================================================
# NEW CLIENT SETUP SCRIPT
# Run: bash setup.sh
# ============================================================

echo "=== Electrical Masters — New Client Setup ==="
echo ""

read -p "Client last name (e.g. smith): " CLIENT
read -p "Client city (e.g. Sandy Springs): " CITY
read -p "Client state (e.g. GA): " STATE
read -p "Server IP on client network (e.g. 10.0.1.100): " SERVER_IP
read -p "GPS latitude (from Home Assistant): " LAT
read -p "GPS longitude (from Home Assistant): " LON
read -p "Timezone (e.g. America/New_York): " TZ

CLIENT_LOWER=$(echo "$CLIENT" | tr '[:upper:]' '[:lower:]')
CLIENT_DOMAIN="${CLIENT_LOWER}.home"

echo ""
echo "Applying configuration..."

# Replace placeholders in all relevant files
find . -type f \( -name "*.html" -o -name "*.conf" -o -name "*.yml" -o -name "*.md" \) | while read f; do
  sed -i.bak \
    -e "s/CLIENT_LOWER/${CLIENT_LOWER}/g" \
    -e "s/CLIENT\.home/${CLIENT_DOMAIN}/g" \
    -e "s/CLIENT_NAME/${CLIENT}/g" \
    -e "s/CLIENT_CITY/${CITY}/g" \
    -e "s/CLIENT_STATE/${STATE}/g" \
    -e "s/SERVER_IP/${SERVER_IP}/g" \
    -e "s/CLIENT_LAT/${LAT}/g" \
    -e "s/CLIENT_LON/${LON}/g" \
    -e "s/CLIENT_TZ/${TZ}/g" \
    "$f" && rm -f "${f}.bak"
done

echo ""
echo "✅ Setup complete for: ${CLIENT} Home"
echo ""
echo "Next steps:"
echo "  1. Copy .env.example → .env.local and fill in passwords"
echo "  2. Add SSH entry to ~/.ssh/config for ${CLIENT_LOWER}-local and ${CLIENT_LOWER}-remote"
echo "  3. Run: docker compose --env-file .env.local up -d"
echo "  4. See memory.md for the full installation checklist"
