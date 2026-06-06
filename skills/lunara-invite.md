# lunara-invite

Crea una invitación de Lunara y envía el email al cliente via Resend.

## Uso

```
/lunara-invite <email> <plan> <duración>
```

### Ejemplos
```
/lunara-invite juan@gmail.com basic 3m
/lunara-invite maria@gmail.com standard 1m
/lunara-invite vip@gmail.com premium 1y
```

## Parámetros

| Parámetro | Opciones | Notas |
|-----------|----------|-------|
| email | cualquier email | destinatario de la invitación |
| plan | `basic`, `standard`, `premium` | determina límites en Jellyfin |
| duración | `1m`, `3m`, `6m`, `1y`, `forever` | 30/90/180/365/36500 días |

## Planes

| Plan | wizard_bundle_id | Streams | Bitrate | Descargas |
|------|-----------------|---------|---------|-----------|
| basic | 1 | 1 | 8 Mbps | No |
| standard | 2 | 2 | 25 Mbps | No |
| premium | 3 | 4 | Ilimitado | Sí |
| basic-forever | 4 | 1 | 8 Mbps | No |

## Flujo de ejecución

1. Generar código de invitación único (10 chars)
2. Insertar en DB de Wizarr (`~/lunara/wizarr/database/database.db`) en el servidor Matamoros
3. Enviar email via Resend (`re_...` en `.tokens.db` service=`lunara-resend`)
4. Confirmar con el link generado

## Comandos clave

```bash
# Crear invitación en DB (desde matamoros-local)
ssh matamoros-local "sqlite3 ~/lunara/wizarr/database/database.db \"
INSERT INTO invitation (code, used, created, expires, unlimited, duration,
  server_id, wizard_bundle_id, allow_downloads, max_active_sessions, create_ldap_user)
VALUES ('<CODE>', 0, datetime('now'), datetime('now', '+7 days'),
  0, '<DIAS>', 1, <BUNDLE_ID>, <DOWNLOADS>, <STREAMS>, 0)\""

# URL de invitación
https://invite.lunara.video/j/<CODE>

# Enviar email via Resend (obtener key completo de .tokens.db)
curl -X POST https://api.resend.com/emails \
  -H "Authorization: Bearer <RESEND_KEY>" \
  -H "Content-Type: application/json" \
  -d '{"from":"Lunara <noreply@lunara.video>","to":["<EMAIL>"],...}'
```

## Notas

- El Wizarr API key (`.tokens.db` service=`lunara-wizarr-api`) requiere la key en texto plano — si da Unauthorized, la key fue rotada y hay que generar una nueva desde el admin de Wizarr: `http://192.168.1.200:5690`
- Insertar directo en DB es el fallback confiable cuando el API key no funciona
- El link de invitación usa el patrón `/j/<CODE>` (no `/i/`)
- `expires_in_days=7` en la tabla = cuánto tiempo tiene el usuario para hacer clic (no la duración de la cuenta — eso es `duration`)
