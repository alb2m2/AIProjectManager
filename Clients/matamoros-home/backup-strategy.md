# Estrategia de Backups — Servidor Matamoros

> Última actualización: 2026-05-26

---

## Qué vive en el pool ZFS y cómo se accede

| Dataset | Mountpoint | Estructura en disco | Acceso humano directo | Acceso sin servidor |
|---------|-----------|--------------------|-----------------------|---------------------|
| `tank/music` | `/mnt/data/music` | `Artista/Album/Track.mp3` — carpetas normales | ✅ SFTP / Samba (pendiente) | ✅ Copiar archivos |
| `tank/media` | `/mnt/data/media` | `Película.2017/archivo.mkv` — carpetas normales | ✅ SFTP / Samba (pendiente) | ✅ Copiar archivos |
| `tank/nextcloud` → `data/` | `/mnt/data/nextcloud/data/[user]/files/` | Tus archivos en su estructura original | ✅ SFTP con ruta completa | ✅ Copiar archivos |
| `tank/nextcloud` → `db/` | `/mnt/data/nextcloud/db/` | Binarios internos MariaDB | ❌ App only | ❌ Solo con mysqldump |
| `tank/photos` | `/mnt/data/photos` | `thumbs/[UUID]/[hash]/…` — estructura interna Immich | ❌ App only | ❌ Sin Immich los archivos son irrecuperables como fotos |
| `tank/backups` | `/mnt/data/backups` | Archivos `.tar` de HA | ⚠️ Extraíble con `tar` | ⚠️ Necesita HA para restaurar correctamente |

### Implicaciones para backup y recuperación

**Música y películas** — los archivos están en formato estándar. Si el servidor muere, se pueden copiar directamente a otro equipo y reproducir sin ninguna app. El backup en B2 no cubre estas (muy grandes, re-descargables), pero el ZFS mirror local protege contra falla de disco.

**Nextcloud** — los archivos de usuario en `data/[user]/files/` son recuperables directamente. El dump SQL diario (2:45am) permite reconstruir la DB sin perder nada.

**Immich (fotos)** — ⚠️ **dependencia crítica de la app**. Sin Immich corriendo, las fotos en `/mnt/data/photos` no son navegables. Los archivos existen pero están organizados por UUID interno. Por eso el backup en B2 es esencial — permite restaurar Immich completo en un nuevo servidor.

**Acceso directo hoy** — solo vía SFTP (requiere cliente como Cyberduck + credenciales SSH). Cuando se configure **Samba** (`tank/shared`, Fase 4), música y películas serán accesibles desde cualquier Mac/PC de la red como unidad de red.

---

## Resumen ejecutivo

El servidor tiene **tres capas de protección**. Cada una cubre un tipo de falla diferente. Ninguna por sí sola es suficiente — las tres juntas cubren todos los escenarios relevantes.

| Capa | Mecanismo | Frecuencia | Dónde vive |
|------|-----------|------------|------------|
| 1 — Integridad local | ZFS mirror + snapshots | Continuo / automático | HDDs 4TB en el servidor |
| 2 — Backup remoto | Restic → Backblaze B2 | Diario (3am) | Nube (B2) |
| 3 — Backup HA | HA UI manual | Manual | `/mnt/data/backups` (ZFS) |

---

## Capa 1 — ZFS Mirror + Snapshots (local)

### ¿Qué es?
Los dos discos de 4TB corren como **mirror ZFS**: cada byte escrito en uno se replica automáticamente en el otro. Además, `zfs-auto-snapshot` toma snapshots periódicos.

### ¿Qué protege?
- ✅ Falla de un disco (el mirror cubre)
- ✅ Corrupción silenciosa de datos (ZFS checksums detecta y repara)
- ✅ Borrado accidental de archivos (snapshots permiten recuperar versiones anteriores)

### ¿Qué NO protege?
- ❌ Incendio, robo, inundación (ambos discos en el mismo lugar)
- ❌ Falla simultánea de ambos discos
- ❌ Borrado accidental pasado la ventana de retención (31 días para snapshots diarios)
- ❌ Archivos en el SSD (ha-project/, configs, DBs de HA/Immich)

### Retención de snapshots
| Frecuencia | Cantidad guardada |
|------------|------------------|
| Cada 15 min | 4 (última hora) |
| Cada hora | 24 (último día) |
| Cada día | 31 (último mes) |
| Cada semana | 8 (últimas 8 semanas) |
| Cada mes | 12 (último año) |

### Datasets cubiertos
| Dataset | Mountpoint | Contenido |
|---------|-----------|-----------|
| `tank/photos` | `/mnt/data/photos` | Fotos Immich |
| `tank/music` | `/mnt/data/music` | Biblioteca musical |
| `tank/media` | `/mnt/data/media` | Películas/series Jellyfin |
| `tank/nextcloud` | `/mnt/data/nextcloud` | Datos Nextcloud + MariaDB |
| `tank/backups` | `/mnt/data/backups` | Backups de HA |

### ⚠️ NO cubierto por ZFS
Los siguientes archivos viven en el **SSD** y no tienen snapshots locales:
- `~/ha-project/` (configs, docker-compose, .env)
- `~/ha-project/postgres/pgdata/` (DB de HA producción)
- `~/ha-project/immich-db/` (DB de Immich)
- `~/ha-project/vaultwarden/db.sqlite3` (passwords Vaultwarden)

### Cómo recuperar un archivo de ZFS
```bash
# Ver snapshots disponibles
zfs list -t snapshot

# Acceder a archivos (son carpetas normales)
ls /mnt/data/photos/.zfs/snapshot/

# Recuperar archivo específico
cp /mnt/data/photos/.zfs/snapshot/zfs-auto-snap_daily-FECHA/archivo.jpg /mnt/data/photos/
```

---

## Capa 2 — Restic → Backblaze B2 (remoto)

### ¿Qué es?
**Restic** es una herramienta de backup con deduplicación y encriptación. Sube los datos encriptados a **Backblaze B2** (nube), operado desde un cron job diario a las 3am.

### ¿Qué protege?
- ✅ Desastre físico (incendio, robo, inundación)
- ✅ Falla total del servidor
- ✅ Borrado accidental de configs críticos
- ✅ Passwords de Vaultwarden (el único backup que tienen)
- ✅ Configuración completa de HA
- ✅ Fotos de Immich (copia remota además del ZFS local)
- ✅ Datos de Nextcloud (archivos de usuario + MariaDB)

### ¿Qué NO cubre Restic?
- ❌ Música (3.3GB — se puede re-ripear, costo no justificado)
- ❌ Películas/series (25GB — se pueden re-descargar)
- ❌ DBs operacionales en runtime (postgres/pgdata, immich-db) — son muy grandes y cambian constantemente; en caso de desastre se reconstruyen desde las configs y datos de usuario
- ❌ Cache de Navidrome
- ❌ Datos de Portainer (runtime)

### ¿Qué incluye exactamente?
```
/home/amatamoros/ha-project/          ← todo, excepto:
  ├── ✅ docker-compose.yml
  ├── ✅ .env
  ├── ✅ ha-config/                   (toda la config de HA)
  ├── ✅ homepage/
  ├── ✅ nextcloud/config/
  ├── ✅ ssl/
  ├── ✅ status-api/
  ├── ✅ adguard/
  ├── ✅ nginx-proxy/
  ├── ✅ vaultwarden/db.sqlite3       (passwords — checkpoint WAL antes de backup)
  ├── ✅ credentials.md + memory.md
  ├── ❌ nextcloud/apps/              (345MB — descargable del app store)
  ├── ❌ immich-db/                   (DB runtime)
  ├── ❌ postgres/pgdata/             (DB runtime)
  ├── ❌ navidrome/cache/
  └── ❌ portainer/

/mnt/data/photos/                     ← fotos Immich (180MB)
/mnt/data/nextcloud/data/             ← archivos usuarios Nextcloud (1.3GB)
/mnt/data/nextcloud/db/               ← MariaDB Nextcloud (26MB)
```

### Tamaño y costo
| Métrica | Valor |
|---------|-------|
| Tamaño inicial | ~1.6 GB comprimido |
| Plan B2 | Free tier (10 GB gratis) |
| Costo mensual | $0.00 |

### Credenciales B2
| Campo | Valor |
|-------|-------|
| Bucket | `matamoros-backups` |
| Endpoint | `s3.us-east-005.backblazeb2.com` |
| Repository ID | `f93adca9bb` |
| RESTIC_PASSWORD | ver `credentials.md` |

### Retención de snapshots Restic
| Política | Cantidad |
|----------|---------|
| Diarios | 7 |
| Semanales | 4 |
| Mensuales | 12 |

### Cron (automático — 3am diario)
```
0 3 * * * root /usr/local/bin/restic-backup.sh
```
Log: `/var/log/restic-backup.log`

### UI — Backrest
Web interface para ver snapshots y restaurar archivos: `http://192.168.1.200:9898`

**Configurado (2026-05-26):**
- Repositorio: `b2-matamoros` conectado a Backblaze B2
- Plan: `matamoros-daily` — 3am diario, retención 7 daily / 4 weekly / 12 monthly
- Paths: `/data/ha-project`, `/data/photos`, `/data/nextcloud/data`
- Excluye: `nextcloud/apps`, `immich-db`, `postgres`, `navidrome/cache`, `portainer`, `jellyfin/cache`
- Post-backup hook: escribe `/config/last-backup.json` → leído por status-api para homepage

### Nextcloud DB (MariaDB)
Los archivos crudos de MariaDB NO se respaldan con Backrest (riesgo de inconsistencia).
En su lugar, un cron corre `mysqldump` a las **2:45am** (antes del backup de las 3am):
- Script: `/usr/local/bin/nextcloud-db-dump.sh`
- Output: `~/ha-project/backrest-dumps/nextcloud-db.sql`
- Backrest incluye el dump via `/data/ha-project/backrest-dumps/`

### Cómo restaurar un archivo con Restic (CLI)
```bash
# Ver snapshots
sudo bash -c 'source /etc/restic/b2.env && restic snapshots'

# Buscar un archivo en un snapshot
sudo bash -c 'source /etc/restic/b2.env && restic ls latest /home/amatamoros/ha-project/vaultwarden'

# Restaurar archivo específico
sudo bash -c 'source /etc/restic/b2.env && restic restore latest \
  --include /home/amatamoros/ha-project/vaultwarden/db.sqlite3 \
  --target /tmp/restore'
```

---

## Capa 3 — HA Backups (local/manual)

### ¿Qué es?
Home Assistant genera archivos `.tar` con toda su configuración y estado. Se guardan en `/mnt/data/backups/` (ZFS — protegido por mirror y snapshots).

### ¿Qué protege?
- ✅ Rollback rápido de HA ante un cambio que rompe algo
- ✅ Snapshot completo de HA en un momento específico

### ¿Qué NO cubre?
- ❌ Es manual — solo existe si alguien lo crea desde la UI
- ❌ No tiene schedule automático configurado

### Cómo crear un backup de HA
HA UI → Settings → System → Backups → Create Backup

### Cómo restaurar un backup de HA
HA UI → Settings → System → Backups → seleccionar backup → Restore

---

## Mapa de cobertura completo

| Dato | ZFS local | Restic B2 | HA backup |
|------|-----------|-----------|-----------|
| Fotos (Immich) | ✅ | ✅ | — |
| Música | ✅ | ❌ | — |
| Películas | ✅ | ❌ | — |
| Nextcloud data (archivos) | ✅ | ✅ | — |
| Nextcloud DB (MariaDB) | ✅ | ✅ | — |
| Passwords (Vaultwarden) | ❌ SSD | ✅ | — |
| Config HA | ❌ SSD | ✅ | ✅ |
| docker-compose + .env | ❌ SSD | ✅ | — |
| DB HA (PostgreSQL) | ❌ SSD | ❌ | ✅ parcial |
| DB Immich (PostgreSQL) | ❌ SSD | ❌ | — |

---

## Escenarios de recuperación

### "Borré un archivo de fotos"
→ Recuperar de ZFS snapshot: `.zfs/snapshot/` en `/mnt/data/photos`

### "El servidor se incendió"
→ Nuevo servidor → `restic restore` desde B2 → reconstruir stack

### "HA se rompió tras un cambio"
→ HA UI → Backups → Restore (si hay backup reciente) o `restic restore` de B2

### "Perdí acceso a Vaultwarden"
→ `restic restore` del `db.sqlite3` desde B2

### "Se corrompió un disco"
→ ZFS detecta y repara automáticamente desde el mirror

### "Fallaron ambos discos"
→ Recuperar fotos y Nextcloud desde B2. Música y películas: re-adquirir.

---

## Pendientes

- [ ] **Verificar primer backup** — corre esta noche a las 3am, verificar logs en Backrest UI
- [ ] **HA backup automático** — configurar mensual desde HA UI o automatización
- [ ] **Backrest auth** — habilitar cuando se exponga fuera de LAN (actualmente protegido por UFW)
