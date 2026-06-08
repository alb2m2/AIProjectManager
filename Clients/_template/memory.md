# [CLIENT NAME] — Project State

## Last Updated
[DATE]

## Status
🟡 In progress

---

## Client Info
| Field | Value |
|-------|-------|
| Client Name | |
| Address | |
| Email | |
| Phone | |
| Network | 10.0.x.x |
| Domain | [name].duckdns.org |

## Server Specs
| Field | Value |
|-------|-------|
| Hostname | |
| Username | ha_[name] |
| Static IP (client network) | 10.0.x.x |

## SSH Access
```bash
ssh [client]-local   # dev network
ssh [client]-remote  # via WireGuard
```

## Services
| Service | Port | Status |
|---------|------|--------|
| Homepage | 80 | |
| Home Assistant | 8123 | |
| Nextcloud | 8090 | |
| WireGuard | 51821 | |
| Vaultwarden | 8888 | |
| AdGuard | 3000 | |
| Status API | 8081 | |

## Credentials (Bitwarden)
| Service | Username |
|---------|----------|
| Ubuntu | ha_[name] |
| HA | |
| Nextcloud | |
| AdGuard | |
| wg-easy | |
| Vaultwarden admin token | |

## Utilities (Homepage)
| Service | Provider | URL |
|---------|----------|-----|
| Electricity | | |
| Gas | | |
| Water | | |
| Internet | | |
| Cell | | |
| Trash | | |

## WireGuard Peers
| Peer | Device | Status |
|------|--------|--------|
| EM-Alberto | MacBook | ✅ |

## Checklist — Installation Day
- [ ] Formulario de servicios completado por cliente
- [ ] IP estática configurada en red cliente
- [ ] Puerto 51820/udp abierto en router
- [ ] DNS del router apuntando al servidor
- [ ] Cuenta Vaultwarden creada ([email])
- [ ] WireGuard instalado en dispositivos del cliente
- [ ] QR codes escaneados
- [ ] Homepage funciona en todos los dispositivos
- [ ] HA en inglés confirmado
- [ ] Test VPN desde datos móviles

## Pending
- [ ]
