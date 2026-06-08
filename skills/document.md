# /document

## Qué hace
Documenta un cambio en el stack de matamoros-home de forma consistente en los 3 lugares donde vive la documentación, sin contradicciones y siguiendo el estilo establecido.

## Los 3 lugares de documentación

| Dónde | Formato | Audiencia | Acceso |
|-------|---------|-----------|--------|
| `server-docs` (Gitea) | Markdown técnico | Yo (admin) | `http://192.168.1.200:3100/alb2m2/server-docs` |
| `docs-dev.html` | HTML con secciones | Admin técnico | `http://192.168.1.200/docs-dev.html` |
| `docs-user.html` | HTML simplificado | Alberto (usuario) | `http://192.168.1.200/docs-user.html` |

## Cuándo usarlo
```
/document
```
Usar después de cualquier cambio real al stack: nuevo container, cambio de config, nuevo servicio, fix importante, cambio de puerto, credencial nueva.

## Workflow exacto (siempre en este orden)

### Paso 1 — Leer antes de escribir
Antes de modificar cualquier archivo, leer los archivos afectados en los 3 lugares:
```python
# server-docs via Gitea API
GET http://192.168.1.200:3100/api/v1/repos/alb2m2/server-docs/raw/<archivo>
# Auth: Basic alb2m2:Pd0DmEvgbSUTiM (credenciales en .tokens.db)
```
Archivos por tipo de cambio:
- Nuevo container → `docker.md`, `README.md`, sección relevante en `services/`
- Cambio de red/VPN → `network.md`, `services/security.md`
- Cambio de *arr stack → `services/arr-stack.md`
- Nuevo env var → `env-reference.md`
- Cambio en homepage/monitor → `homepage.md`
- Cambio en backups → `backups.md`

### Paso 2 — Identificar qué contradice o falta
Comparar el estado actual del servidor con lo documentado. Marcar:
- Líneas que mienten (config antigua, puerto incorrecto, container desaparecido)
- Gaps (feature existe pero no está documentada)
- No tocar lo que no cambió

### Paso 3 — Actualizar server-docs via Gitea API
```python
# 1. GET el SHA del archivo
GET /api/v1/repos/alb2m2/server-docs/contents/<path>
# 2. PUT con contenido nuevo (base64) + SHA
PUT /api/v1/repos/alb2m2/server-docs/contents/<path>
{
  "message": "descripción del cambio",
  "content": "<base64 del contenido>",
  "sha": "<sha del paso 1>"
}
```
Usar commit messages en inglés, descriptivos, una línea.

### Paso 4 — Actualizar docs-dev.html en el servidor
```bash
ssh matamoros-local "python3 -c '...'"  # edición quirúrgica con replace
```
Reglas:
- Misma estructura de secciones que server-docs
- Usar `<h2>` para secciones principales, `<h3>` para subsecciones
- Tablas HTML para configs, `<pre><code>` para comandos
- Añadir `id="<anchor>"` a cada `<section>` nueva
- Añadir link en el sidebar (`<a href="#anchor">Nombre</a>`)
- Nunca eliminar secciones existentes — solo actualizar o añadir

### Paso 5 — Actualizar docs-user.html en el servidor
Solo documentar lo que el usuario necesita saber:
- Qué hace el servicio (beneficio, no arquitectura)
- Cómo usarlo (pasos concretos)
- Qué hacer si algo falla (síntoma → acción)
- Nunca mencionar Docker, YAML, contenedores, puertos internos
- Añadir `id="<anchor>"` y link en sidebar

### Paso 6 — Verificar consistencia cruzada
Antes de terminar, checar que estos valores son idénticos en los 3 lugares:
- IPs, puertos, nombres de containers
- URLs de servicios
- Nombres de env vars
- Hosts de clientes (*arr → download client host)
- Conteo de containers en docker.md

### Paso 7 — Confirmar con grep
```bash
# Buscar referencias a lo que cambió para detectar instancias olvidadas
ssh matamoros-local "grep -rn 'término_viejo' ~/ha-project/homepage/"
```

## Estructura de server-docs

```
server-docs/
├── README.md          ← tabla de servicios + URLs + conteo total
├── docker.md          ← TODOS los containers, imágenes, puertos, red, volúmenes
├── network.md         ← nginx, DNS, WireGuard, Gluetun/AirVPN, UFW
├── storage.md         ← ZFS pool, datasets, snapshots
├── backups.md         ← Restic → B2, cron, retention
├── hardware.md        ← CPU, RAM, discos, GPU
├── homepage.md        ← index.html + admin.html + status-api endpoints
├── env-reference.md   ← todas las variables de .env.local
└── services/
    ├── home-assistant.md
    ├── nextcloud.md
    ├── media.md
    ├── security.md    ← WireGuard, AdGuard, Vaultwarden, Gluetun, Uptime Kuma
    ├── arr-stack.md   ← *arr, qBittorrent, FlareSolverr
    └── ops.md         ← Portainer, Gitea, Grocy, Open WebUI, Status API, Uptime Kuma, Backrest
```

## Qué va en cada doc

| Dato | server-docs | docs-dev | docs-user |
|------|-------------|----------|-----------|
| Nombre del container | ✅ | ✅ | ❌ |
| Puerto host | ✅ | ✅ | solo si es una URL de usuario |
| Imagen Docker | ✅ | ✅ | ❌ |
| Variables de entorno | ✅ (env-reference.md) | ✅ | ❌ |
| URL de acceso | ✅ | ✅ | ✅ |
| Cómo usarlo (pasos) | parcial | ✅ | ✅ |
| Por qué existe | ❌ | ✅ | ✅ (en lenguaje simple) |
| Troubleshooting técnico | ✅ (lessons learned) | ✅ | solo síntoma→acción |
| Credenciales | nunca | nunca | nunca |

## Notas importantes
- **Credenciales de Gitea** están en `.tokens.db` bajo `client=matamoros, app=gitea`
- **No hardcodear IPs** en la documentación del usuario — usar nombres de servicio
- **docker.md** es la fuente de verdad para el conteo total de containers
- Si cambias el host de un download client en *arr, actualizar en los 3 lugares Y en el compose
- Después de actualizar docs-dev.html y docs-user.html, el nginx static sirve los cambios inmediatamente (no requiere restart)
