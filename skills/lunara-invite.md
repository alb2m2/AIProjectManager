# lunara-invite

Crea una invitación de Lunara y ejecuta el flujo completo: DB → email → Telegram.

## Uso

```
/lunara-invite <email> <plan> <duración>
```

Si el usuario ya creó la invitación en Wizarr y solo pide enviarla:
```
/lunara-invite <email> <código-existente>
```

### Ejemplos
```
/lunara-invite juan@gmail.com basic 1m
/lunara-invite maria@gmail.com standard 3m
/lunara-invite vip@gmail.com premium 1y
/lunara-invite cinthia@gmail.com ISCOA1MBAS        ← código ya creado
```

## Planes

| Plan | wizard_bundle_id | Streams | Descargas | Duración típica |
|------|-----------------|---------|-----------|-----------------|
| basic | 1 | 1 | No | 1m / 3m |
| standard | 2 | 2 | No | 1m / 3m |
| premium | 3 | 4 | Sí | 1m+ |
| basic-forever | 4 | 1 | No | forever |

Duraciones: `1m`=30d · `3m`=90d · `6m`=180d · `1y`=365d · `forever`=36500d

## Flujo obligatorio (3 pasos, siempre los 3)

### Paso 1 — Crear invitación en Wizarr DB

```bash
CODE=$(python3 -c "import random,string; print(''.join(random.choices(string.ascii_uppercase+string.digits,k=10)))")

ssh matamoros-local "sqlite3 /home/amatamoros/lunara/wizarr/database/database.db \"
INSERT INTO invitation (code, used, created, expires, unlimited, duration,
  server_id, wizard_bundle_id, allow_downloads, max_active_sessions, create_ldap_user)
VALUES ('$CODE', 0, datetime('now'), datetime('now', '+7 days'),
  0, '<DIAS>', 1, <BUNDLE_ID>, <DOWNLOADS>, <STREAMS>, 0)\""

echo "https://invite.lunara.video/j/$CODE"
```

Valores por plan:

| Plan | DIAS | BUNDLE_ID | DOWNLOADS | STREAMS |
|------|------|-----------|-----------|---------|
| basic | 30 | 1 | 0 | 1 |
| standard | 30 | 2 | 0 | 2 |
| premium | 30 | 3 | 1 | 4 |
| basic-forever | 36500 | 4 | 0 | 1 |

Si el código ya existe (usuario lo creó en Wizarr), saltar este paso.

### Paso 2 — Enviar email con template completo

**IMPORTANTE:** `curl` y `urllib` fallan con Cloudflare 1010 en api.resend.com.
Siempre enviar desde dentro del container `status-api` usando la librería `requests`.

Credenciales: `sqlite3 /home/amatamoros/ha-project/.tokens.db "SELECT credential FROM tokens WHERE service='lunara-resend';"`

Flujo:

```bash
# 1. Escribir script en local
cat > /tmp/lunara_invite.py << 'PYEOF'
import requests

TOKEN  = "<RESEND_TOKEN>"
CODE   = "<CODE>"
TO     = "<EMAIL>"
NAME   = "<NOMBRE>"          # primer nombre si se conoce, si no "there"
JOIN   = f"https://invite.lunara.video/j/{CODE}"
EXPIRY = "<FECHA>"           # ej. "June 14, 2026"

html = f"""<!DOCTYPE html>
<html lang="en">
<head><meta charset="UTF-8"><title>You're invited to Lunara</title></head>
<body style="margin:0;padding:40px 16px;background:#0a0814;font-family:sans-serif">
<div style="max-width:540px;margin:0 auto">
  <div style="text-align:center;margin-bottom:40px">
    <div style="font-size:26px;color:#c8bcf0;letter-spacing:0.08em">&#10022; Lunara</div>
    <div style="width:40px;height:1px;background:linear-gradient(90deg,transparent,#4b3d8f,transparent);margin:12px auto 0"></div>
  </div>
  <p style="color:#c8bcf0;font-size:15px;line-height:1.6;margin:0 0 8px">Hi {NAME},</p>
  <p style="color:#8a7db8;font-size:14px;line-height:1.7;margin:0 0 32px">
    You have been invited to <strong style="color:#c8bcf0;font-weight:500">Lunara</strong> —
    a private streaming service with movies and TV shows in 4K HDR. Your access is ready.
  </p>
  <div style="background:#0f0c1f;border:1px solid #2a2245;border-radius:8px;padding:28px 24px;text-align:center;margin-bottom:36px">
    <div style="font-size:18px;color:#c8bcf0;margin-bottom:20px">Create your account</div>
    <a href="{JOIN}" style="display:inline-block;background:linear-gradient(135deg,#4b3d8f,#6b5ab8);color:#e8e0ff;text-decoration:none;font-size:14px;font-weight:500;padding:14px 32px;border-radius:6px;margin-bottom:16px">Accept Invitation</a>
    <div style="font-size:11px;color:#4b3d8f">Link expires {EXPIRY}</div>
  </div>
  <div style="font-size:13px;color:#9b85d4;letter-spacing:0.1em;text-transform:uppercase;margin-bottom:20px">How to start watching</div>
  <table style="width:100%;border-collapse:collapse">
    <tr><td style="vertical-align:top;padding:0 12px 20px 0;width:28px">
      <div style="background:#1e1a38;border:1px solid #4b3d8f;border-radius:50%;width:22px;height:22px;font-size:11px;color:#9b85d4;text-align:center;line-height:22px;font-weight:500">1</div>
    </td><td style="vertical-align:top;padding:0 0 20px;color:#8a7db8;font-size:14px;line-height:1.6">
      Click the button above and <strong style="color:#c8bcf0;font-weight:500">choose your username and password.</strong> You will use these to log in.
    </td></tr>
    <tr><td style="vertical-align:top;padding:0 12px 20px 0">
      <div style="background:#1e1a38;border:1px solid #4b3d8f;border-radius:50%;width:22px;height:22px;font-size:11px;color:#9b85d4;text-align:center;line-height:22px;font-weight:500">2</div>
    </td><td style="vertical-align:top;padding:0 0 20px;color:#8a7db8;font-size:14px;line-height:1.6">
      <strong style="color:#c8bcf0;font-weight:500">Download Jellyfin</strong> for your device:<br><br>
      <a href="https://apps.apple.com/app/jellyfin-mobile/id1480192618" style="text-decoration:none">
        <img src="https://tools.applemediaservices.com/api/badges/download-on-the-app-store/black/en-us?size=250x83" alt="App Store" height="38" style="border-radius:6px;vertical-align:middle;margin-right:8px">
      </a>
      <a href="https://play.google.com/store/apps/details?id=org.jellyfin.mobile" style="text-decoration:none">
        <img src="https://play.google.com/intl/en_us/badges/static/images/badges/en_badge_web_generic.png" alt="Google Play" height="46" style="vertical-align:middle;margin:-4px 0;border-radius:6px">
      </a>
      <br><span style="font-size:11px;color:#4b3d8f;margin-top:6px;display:block">Also available for PC, Smart TV, and Android TV</span>
    </td></tr>
    <tr><td style="vertical-align:top;padding:0 12px 20px 0">
      <div style="background:#1e1a38;border:1px solid #4b3d8f;border-radius:50%;width:22px;height:22px;font-size:11px;color:#9b85d4;text-align:center;line-height:22px;font-weight:500">3</div>
    </td><td style="vertical-align:top;padding:0 0 20px;color:#8a7db8;font-size:14px;line-height:1.6">
      Open the app and tap <strong style="color:#c8bcf0;font-weight:500">Add Server.</strong> Enter this URL:<br>
      <span style="display:inline-block;background:#0a0814;border:1px solid #2a2245;border-radius:4px;padding:8px 14px;font-size:13px;color:#9b85d4;font-family:'Courier New',monospace;margin-top:6px">https://stream.lunara.video</span>
    </td></tr>
    <tr><td style="vertical-align:top;padding:0 12px 0 0">
      <div style="background:#1e1a38;border:1px solid #4b3d8f;border-radius:50%;width:22px;height:22px;font-size:11px;color:#9b85d4;text-align:center;line-height:22px;font-weight:500">4</div>
    </td><td style="vertical-align:top;color:#8a7db8;font-size:14px;line-height:1.6">
      Sign in with the <strong style="color:#c8bcf0;font-weight:500">username and password you created in step 1.</strong>
    </td></tr>
  </table>
  <div style="border-top:1px solid #1a1533;margin-top:36px;padding-top:24px;text-align:center">
    <p style="font-size:13px;color:#6b5fa0;margin:0 0 8px">Questions? <a href="https://t.me/airtorrent_bot" style="color:#9b85d4;text-decoration:none">t.me/airtorrent_bot</a></p>
    <p style="font-size:11px;color:#2a2245;letter-spacing:0.1em;text-transform:uppercase;margin:0">&#10022; Lunara &mdash; Premium Streaming</p>
  </div>
</div>
</body>
</html>"""

r = requests.post(
    "https://api.resend.com/emails",
    headers={"Authorization": f"Bearer {TOKEN}", "Content-Type": "application/json"},
    json={"from": "Lunara <noreply@lunara.video>", "to": [TO],
          "subject": "You're invited to Lunara", "html": html},
    timeout=10,
)
print(r.status_code, r.text)
PYEOF

# 2. Copiar y ejecutar en el container
scp /tmp/lunara_invite.py matamoros-local:/tmp/
ssh matamoros-local "docker cp /tmp/lunara_invite.py status-api:/tmp/ && docker exec status-api python3 /tmp/lunara_invite.py"
```

### Paso 3 — Notificación Telegram a Alberto (obligatorio)

Bot: `airtorrent_bot` — token en `.tokens.db` service=`lunara-telegram-bot`
Chat ID: `5025498874`

```bash
MSG=$(printf '✦ Lunara — Acceso creado\n\nPara: %s\nPlan: %s | %s\n\nLink de invitacion (valido 7 dias):\nhttps://invite.lunara.video/j/%s\n\n— Instrucciones para el cliente —\n\n1. Haz clic en el link y crea tu usuario y contrasena\n2. Descarga la app Jellyfin:\n   iPhone/iPad: App Store\n   Android: Google Play\n   Smart TV / Android TV: busca "Jellyfin"\n3. Abre la app y toca Agregar servidor\n4. URL del servidor: https://stream.lunara.video\n5. Inicia sesion con el usuario y contrasena del paso 1\n\nSoporte: t.me/airtorrent_bot' \
  "<EMAIL>" "<PLAN>" "<DURACION>" "<CODE>")

curl -s -X POST "https://api.telegram.org/bot8540736077:AAFi0YtJxO4ut8X5dRlyJif03yh8Gv8vhzo/sendMessage" \
  -H "Content-Type: application/json" \
  -d "{\"chat_id\":\"5025498874\",\"text\":$(echo "$MSG" | python3 -c 'import json,sys; print(json.dumps(sys.stdin.read()))')}" \
  | python3 -c "import json,sys; r=json.load(sys.stdin); print('OK' if r.get('ok') else r)"
```

## Notas críticas

- **Resend requiere `requests`** — `curl` y `urllib` dan Cloudflare 1010. Siempre ejecutar el script Python desde dentro del container `status-api` vía `docker exec`.
- **Token airtorrent_bot** — guardado en `.tokens.db` en el server (`/home/amatamoros/ha-project/.tokens.db`), service=`lunara-telegram-bot`. El token correcto tiene `xO4` (letra O), no `x04` (cero).
- **Link de invitación** — patrón `/j/<CODE>` (no `/i/`).
- **Expiry en DB** = ventana para hacer clic en el link (7 días). `duration` = duración de la cuenta (30, 90, 365 días).
- **Si el usuario ya creó el invite** en Wizarr — consultar el código: `sqlite3 ~/lunara/wizarr/database/database.db "SELECT code, wizard_bundle_id, expires FROM invitation ORDER BY id DESC LIMIT 5;"` — saltar Paso 1, ejecutar Paso 2 y 3.
- **Preview del email**: `AI Solutions/jellyfin service/email-preview.html`
