# Alberto Matamoros — Project State

## Last Updated
2026-05-21

## Status
🟢 Stack corriendo — post-instalación 2026-05-21

---

## Client Info
| Field | Value |
|-------|-------|
| Client Name | Alberto Matamoros |
| Location | Sandy Springs, GA |
| Email | alberto.matamoros@cobblights.pro |
| Phone | (786) 847-9619 |
| Network (local) | 192.168.1.200 |
| Domain | casamatamoros.duckdns.org |
| Homepage domain | matamoros.home |

## Server Specs
| Field | Value |
|-------|-------|
| Hostname | hmatamoros |
| Username | amatamoros |
| Static IP | 192.168.1.200 |
| Gateway | 192.168.1.1 |
| Timezone | America/New_York |

## SSH Access
```bash
ssh matamoros-local    # 192.168.1.200 (red local)
ssh matamoros-remote   # via WireGuard (después de instalar)
```

## Services
| Service | Port | URL | Status |
|---------|------|-----|--------|
| Homepage | 80 / 443 | http://matamoros.home | ⬜ |
| Home Assistant prod | 8123 | http://matamoros.home/ha | ⬜ |
| Home Assistant test | 8124 | http://192.168.1.200:8124 | ⬜ |
| Nextcloud | 8090 | https://matamoros.home/cloud | ⬜ |
| WireGuard UI | 51821 | http://192.168.1.200:51821 | ⬜ |
| Vaultwarden | 8888 | https://vault.casamatamoros.duckdns.org | ⬜ |
| AdGuard | 3000 | http://192.168.1.200:3000 | ⬜ |
| Status API | 8081 | http://192.168.1.200:8081 | ⬜ |
| Portainer | 9000 | http://192.168.1.200:9000 | ⬜ |

## WireGuard Peers
| Peer | Device | Status |
|------|--------|--------|
| EM-Alberto | MacBook | ⬜ pending |

## Checklist — Setup
- [x] SSH key copiada al server
- [x] Docker 29.5.2 instalado
- [x] WG_PASSWORD_HASH generado
- [x] Directorios `/mnt/nextcloud/{data,db,ha-media}` creados
- [x] Stack levantado (12/12 contenedores)
- [x] IP estática 192.168.1.200 en enp6s0
- [x] UFW configurado (todos los puertos)
- [x] Auto-login TTY1 (amatamoros)
- [x] Foxhound .bashrc welcome screen
- [x] Self-signed SSL para matamoros.home (10 años)
- [x] **Cuenta HA creada** — user: alberto (ver credentials.md)
- [ ] **AdGuard DNS rewrite**: matamoros.home → 192.168.1.200 → http://192.168.1.200:3000
- [ ] **Puerto 51820/udp abierto en router**
- [ ] **WireGuard peer EM-Alberto creado** → http://192.168.1.200:51821
- [ ] VW_SMTP_PASSWORD — agregar en .env.local
- [ ] ZeroSSL cert para vault.casamatamoros.duckdns.org (reemplaza placeholder)

## Home Services
| Servicio | Proveedor |
|----------|-----------|
| Electricity | Cobb EMC |
| Internet | Xfinity |
| Gas | GNG (gng.com) |
| Water | Cobb County |
| Trash | Capital Waste (capitalwaste.com) |

## Pending (post-instalación)
- [ ] Portainer admin account setup → http://192.168.1.200:9000
- [ ] Nextcloud admin first login → http://192.168.1.200:8090
- [ ] Vaultwarden admin → http://192.168.1.200:8888/admin (token en credentials.md)
- [ ] HA Long-Lived Token → agregar HA_TOKEN en .env.local para weather location exacta
