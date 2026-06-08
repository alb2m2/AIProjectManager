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
read -p "Server IP on client network (e.g. 10.0.1.100): " 192.168.1.200
read -p "GPS latitude (from Home Assistant): " LAT
read -p "GPS longitude (from Home Assistant): " LON
read -p "Timezone (e.g. America/New_York): " TZ

matamoros=$(echo "$CLIENT" | tr '[:upper:]' '[:lower:]')
matamoros.home="${matamoros}.home"

echo ""
echo "Applying configuration..."

# Replace placeholders in all relevant files
find . -type f \( -name "*.html" -o -name "*.conf" -o -name "*.yml" -o -name "*.md" \) | while read f; do
  sed -i.bak \
    -e "s/matamoros/${matamoros}/g" \
    -e "s/CLIENT\.home/${matamoros.home}/g" \
    -e "s/Matamoros/${CLIENT}/g" \
    -e "s/Sandy Springs/${CITY}/g" \
    -e "s/GA/${STATE}/g" \
    -e "s/192.168.1.200/${192.168.1.200}/g" \
    -e "s/33.9308/${LAT}/g" \
    -e "s/-84.3733/${LON}/g" \
    -e "s/America/New_York/${TZ}/g" \
    "$f" && rm -f "${f}.bak"
done

echo ""
echo "✅ Setup complete for: ${CLIENT} Home"
echo ""
echo "Next steps:"
echo "  1. Copy .env.example → .env.local and fill in passwords"
echo "  2. Add SSH entry to ~/.ssh/config for ${matamoros}-local and ${matamoros}-remote"
echo "  3. Run: docker compose --env-file .env.local up -d"
echo "  4. See memory.md for the full installation checklist"
