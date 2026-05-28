# /fewer-permission-prompts

## Qué hace
Escanea los transcripts de conversaciones anteriores, identifica las herramientas de Bash y MCP que se usan frecuentemente en modo read-only, y añade una allowlist priorizada al `settings.json` del proyecto para reducir los prompts de permiso.

## Cuándo usarlo
- Cuando Claude pide permiso repetidamente para los mismos comandos
- Después de una sesión intensa para "aprender" los patrones de uso
- Para automatizar permisos de comandos seguros (git status, cat, ls, curl GET, etc.)

## Uso
```
/fewer-permission-prompts
```

## Qué añade al settings.json
- Comandos Bash read-only frecuentes (sin escritura, sin destructivos)
- Tools de MCP de solo lectura
- Patrones específicos (no wildcards amplios por seguridad)

## Notas
- Solo añade permisos para comandos que ya se usaron — no adivina
- Revisar el diff de settings.json antes de aceptar
- No añade permisos para comandos destructivos (rm, git push, etc.)
