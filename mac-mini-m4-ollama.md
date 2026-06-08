# Mac Mini M4 — Linux Headless + Ollama

**Máquina:** Mac Mini M4 base, 16GB unified memory  
**IP objetivo:** 192.168.1.201  
**Red:** casamatamoros (misma red que 192.168.1.200)  
**SSH alias a agregar:** `ssh macmini-ollama`

---

## Specs y límites de modelos

| Memoria | OS overhead | Disponible para modelos | Mayor modelo recomendado |
|---------|-------------|------------------------|--------------------------|
| 16GB    | ~2GB        | ~13-14GB               | 14B parámetros (Q4_K_M, ~9GB) |

**Regla de oro:** solo un modelo cargado a la vez en 16GB.

---

## Fase 1: Instalar Asahi Linux (Fedora Remix) en Mac Mini M4

### Prerequisitos
- Mac Mini encendido con macOS
- Acceso físico o pantalla conectada (solo para la instalación inicial)
- Conexión a internet activa

### Paso 1: Correr el instalador Asahi

Desde macOS Terminal en el Mac Mini:

```bash
curl https://alx.sh | sh
```

El instalador corre interactivo:

1. **Elige partición:** Selecciona cuánto espacio darle a Linux. Para servidor dedicado: dar el máximo (dejar mínimo macOS — ~50GB o el mínimo que permita)
2. **Elige distribución:** `Fedora Linux (Minimal)` — sin GUI, ideal para servidor
3. **Sigue las instrucciones:** el instalador va a:
   - Redimensionar partición macOS
   - Crear partición Linux
   - Instalar el bootloader Asahi
4. **Reinicia** cuando te lo pida — primera vez arranca en macOS para completar preparativos
5. **Reinicia de nuevo** — selecciona Fedora en el menú de arranque (manteniendo botón de encendido si hace falta)
6. **Completa el setup inicial** de Fedora (usuario, contraseña, hostname)

### Credenciales a definir durante install
- **Usuario:** `alberto` (o `amatamoros` para consistencia con 192.168.1.200)
- **Hostname:** `macmini-ollama`
- **Contraseña:** guardar en `.tokens.db`

---

## Fase 2: Configuración headless post-instalación

Conectar pantalla + teclado para esto, o via serial/consola.

### 2.1 Actualizar sistema

```bash
sudo dnf update -y
sudo dnf install -y vim curl wget git htop
```

### 2.2 Configurar IP estática (192.168.1.201)

```bash
# Ver el nombre de la interfaz de red
nmcli device status

# Configurar IP estática (reemplaza eth0 con tu interfaz real, ej: enp1s0)
sudo nmcli con mod "Wired connection 1" \
  ipv4.method manual \
  ipv4.addresses 192.168.1.201/24 \
  ipv4.gateway 192.168.1.1 \
  ipv4.dns "192.168.1.200,1.1.1.1"

# Activar cambios
sudo nmcli con up "Wired connection 1"
```

Verificar:
```bash
ip addr show
ping 192.168.1.200
```

### 2.3 Habilitar y asegurar SSH

```bash
sudo systemctl enable --now sshd

# Verificar que corre
sudo systemctl status sshd

# Firewall — abrir SSH
sudo firewall-cmd --permanent --add-service=ssh
sudo firewall-cmd --reload
```

### 2.4 Agregar clave SSH de tu Mac (opcional pero recomendado)

Desde tu Mac principal (192.168.1.200 o tu MacBook):

```bash
ssh-copy-id -i ~/.ssh/id_ed25519.pub alberto@192.168.1.201
```

### 2.5 Agregar alias SSH en tu Mac

Editar `~/.ssh/config` en tu Mac:

```
Host macmini-ollama
    HostName 192.168.1.201
    User alberto
    Port 22
```

Desde este punto: `ssh macmini-ollama` conecta directamente.

### 2.6 Deshabilitar login de contraseña (hardening opcional)

```bash
sudo vim /etc/ssh/sshd_config
# Cambiar/agregar:
PasswordAuthentication no
PubkeyAuthentication yes

sudo systemctl restart sshd
```

---

## Fase 3: Instalar Ollama

```bash
curl -fsSL https://ollama.com/install.sh | sh
```

Ollama se instala como servicio systemd automáticamente.

### 3.1 Configurar Ollama para escuchar en toda la red

Por defecto Ollama solo escucha en `localhost:11434`. Para accederlo desde tu Mac principal:

```bash
sudo systemctl edit ollama
```

Agregar en el editor que abre:

```ini
[Service]
Environment="OLLAMA_HOST=0.0.0.0:11434"
```

Guardar y recargar:

```bash
sudo systemctl daemon-reload
sudo systemctl restart ollama
```

### 3.2 Abrir firewall para Ollama

```bash
sudo firewall-cmd --permanent --add-port=11434/tcp
sudo firewall-cmd --reload
```

### 3.3 Verificar Ollama corriendo

```bash
systemctl status ollama
curl http://192.168.1.201:11434/api/version
```

Desde tu Mac: `curl http://192.168.1.201:11434/api/version` debe responder.

---

## Fase 4: Modelos óptimos para 16GB

### Tamaños en RAM por modelo

| Modelo | Cuantización | RAM usada | Velocidad | Uso recomendado |
|--------|-------------|-----------|-----------|-----------------|
| `qwen2.5:14b` | Q4_K_M | ~9GB | Medio | General — mejor calidad para 16GB |
| `deepseek-r1:14b` | Q4_K_M | ~9GB | Medio | Razonamiento / matemáticas |
| `qwen2.5-coder:14b` | Q4_K_M | ~9GB | Medio | Código — mejor en clase para 16GB |
| `llama3.2:3b` | Q8 | ~2GB | Muy rápido | Respuestas rápidas / streaming |
| `mistral-small:22b` | Q2_K | ~11GB | Lento | Más grande que cabe (calidad reducida) |

### Descargar modelos recomendados

```bash
# Modelo general flagship (mejor calidad/tamaño para 16GB)
ollama pull qwen2.5:14b

# Razonamiento
ollama pull deepseek-r1:14b

# Coding
ollama pull qwen2.5-coder:14b

# Modelo rápido para queries simples
ollama pull llama3.2:3b
```

### Verificar modelos descargados

```bash
ollama list
```

### Probar un modelo

```bash
ollama run qwen2.5:14b "¿Cuál es la capital de Honduras?"
```

---

## Fase 5: Uso desde otros hosts

### Desde la terminal de tu Mac

```bash
# Query directo a Ollama en Mac Mini
curl http://192.168.1.201:11434/api/generate \
  -d '{"model":"qwen2.5:14b","prompt":"Hola, ¿cómo estás?","stream":false}'
```

### Con Open WebUI (interfaz web — opcional)

Puedes correr Open WebUI en `192.168.1.200` apuntando al Ollama del Mac Mini:

```yaml
# En docker-compose del servidor principal
open-webui:
  image: ghcr.io/open-webui/open-webui:main
  ports:
    - "3001:8080"
  environment:
    - OLLAMA_BASE_URL=http://192.168.1.201:11434
```

### Desde VS Code / Claude Code

Usa `http://192.168.1.201:11434` como base URL en cualquier cliente compatible con OpenAI API (Ollama expone compatible OpenAI API en `/v1`).

---

## Troubleshooting

### Asahi Linux no arranca en M4
- Verificar en https://asahilinux.org/fedora/ que M4 base esté en "Supported"
- Si el chip es muy nuevo, puede requerir una versión específica del instalador

### Ollama no tiene GPU en Linux (Apple Silicon)
- En Apple Silicon bajo Linux, Ollama puede correr **solo CPU** si los drivers GPU de Asahi no son compatibles
- El M4 tiene memoria bandwidth de ~120 GB/s — CPU inference es rápido comparado con x86
- Para máxima velocidad, monitorear si Ollama detecta GPU: `ollama run --verbose qwen2.5:14b "test"`
- Si muestra "0 GPU layers" → CPU-only (funciona, ~20-40 tok/s para 14B en M4)

### IP 192.168.1.201 ya tomada
- Verificar con `nmap -sn 192.168.1.0/24` desde cualquier host
- O reservar la IP en el router (Eero): MAC address del Mac Mini → asignar 192.168.1.201

### Ollama no responde en red
```bash
# Verificar que escucha en 0.0.0.0
ss -tlnp | grep 11434

# Verificar firewall
sudo firewall-cmd --list-all
```

---

## Mantenimiento

```bash
# Actualizar Ollama
curl -fsSL https://ollama.com/install.sh | sh

# Ver modelos y tamaños
ollama list

# Borrar un modelo
ollama rm qwen2.5:14b

# Ver logs Ollama
journalctl -u ollama -f

# Uso de RAM
free -h
```

---

## Pendientes post-instalación

- [ ] Reservar IP 192.168.1.201 en Eero (MAC del Mac Mini → IP estática)
- [ ] Agregar `ssh macmini-ollama` al config SSH del Mac
- [ ] Guardar credenciales en `.tokens.db`
- [ ] Verificar GPU layers en Ollama (¿CPU-only o GPU?)
- [ ] Decidir si correr Open WebUI en 192.168.1.200
- [ ] Backup: excluir `/usr/share/ollama/.ollama/models/` del respaldo (modelos son descargables)
