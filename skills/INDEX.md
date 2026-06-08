# Skills Index — Claude Code

Skills disponibles como slash commands (`/nombre`). Cada skill tiene su propio archivo con documentación completa.

---

## Calidad de Código

| Skill | Comando | Cuándo usarlo |
|-------|---------|---------------|
| [code-review](code-review.md) | `/code-review` | Revisar diff antes de push — bugs, simplificación, eficiencia. Flags: `high`, `ultra`, `--fix`, `--comment` |
| [simplify](simplify.md) | `/simplify` | Igual que `/code-review --fix` — revisa Y aplica correcciones en un paso |
| [security-review](security-review.md) | `/security-review` | Auditoría de seguridad del branch — OWASP, credenciales expuestas, permisos |
| [review](review.md) | `/review` | Revisar un Pull Request completo (diseño + correctitud). Opcional: `/review 42` |

---

## Desarrollo

| Skill | Comando | Cuándo usarlo |
|-------|---------|---------------|
| [run](run.md) | `/run` | Arrancar la app del proyecto para ver cambios en vivo |
| [verify](verify.md) | `/verify` | Confirmar que un fix o feature funciona en el flujo real (no solo tests) |
| [init](init.md) | `/init` | Generar o actualizar `CLAUDE.md` analizando el codebase actual |

---

## Configuración

| Skill | Comando | Cuándo usarlo |
|-------|---------|---------------|
| [update-config](update-config.md) | `/update-config` | Hooks automáticos, permisos, env vars, settings.json — cualquier comportamiento "siempre que X" |
| [keybindings-help](keybindings-help.md) | `/keybindings-help` | Personalizar atajos de teclado en `~/.claude/keybindings.json` |
| [fewer-permission-prompts](fewer-permission-prompts.md) | `/fewer-permission-prompts` | Escanear transcripts y añadir allowlist para reducir prompts repetitivos |

---

## Automatización

| Skill | Comando | Cuándo usarlo |
|-------|---------|---------------|
| [loop](loop.md) | `/loop [intervalo] [comando]` | Repetir una tarea cada N minutos dentro de la sesión activa |
| [schedule](schedule.md) | `/schedule` | Crear agentes remotos con cron — persisten aunque Claude esté cerrado |

---

## Lunara

| Skill | Comando | Cuándo usarlo |
|-------|---------|---------------|
| [lunara-invite](lunara-invite.md) | `/lunara-invite <email> <plan> <duración>` | Crear invitación Lunara + enviar email via Resend — inserta en DB Wizarr directamente |
| [lunara-exempt](lunara-exempt.md) | `/lunara-exempt add|remove|list <username>` | Agregar/quitar usuario del cron de plan enforcement (exentos no reciben límites) |
| [sync-subs](sync-subs.md) | `/sync-subs <título>` | Sincronizar subtítulos desincronizados con ffsubsync — detecta offset automáticamente |

---

## Documentación (matamoros-home)

| Skill | Comando | Cuándo usarlo |
|-------|---------|---------------|
| [document](document.md) | `/document` | Después de cualquier cambio al stack — actualiza server-docs (Gitea), docs-dev.html y docs-user.html en los 3 lugares sin contradicciones |

---

## Comunicaciones

| Skill | Comando | Cuándo usarlo |
|-------|---------|---------------|
| [send-email](send-email.md) | `/send-email` | Enviar email desde alberto.matamoros@cobblights.pro via Hostinger SMTP — confirma antes de enviar |

---

## AI / API

| Skill | Comando | Cuándo usarlo |
|-------|---------|---------------|
| [claude-api](claude-api.md) | `/claude-api` | Construir o debuggear apps con la Anthropic SDK — caching, tool use, modelos, migración |

---

## Agentes especializados (Agent tool)

No son slash commands — se invocan internamente con `subagent_type`:

| Agente | Tipo | Uso |
|--------|------|-----|
| General | `claude` | Catch-all para cualquier tarea |
| Claude Code Guide | `claude-code-guide` | Preguntas sobre Claude Code CLI, Agent SDK, Claude API |
| Explore | `Explore` | Búsqueda rápida read-only en el codebase (find, grep, locate) |
| General Purpose | `general-purpose` | Investigación multi-paso, búsquedas amplias en el repo |
| Plan | `Plan` | Diseñar estrategia de implementación antes de escribir código |
| Statusline Setup | `statusline-setup` | Configurar el status line de Claude Code |

---

## Referencia rápida

```
# Antes de push
/code-review high

# Fix automático
/simplify

# Revisar PR de GitHub
/code-review ultra 42

# Ver app en vivo
/run

# Confirmar que funciona
/verify

# Nueva config automática
/update-config

# Tarea cada 5 minutos
/loop 5m /verify

# Cron permanente
/schedule
```
