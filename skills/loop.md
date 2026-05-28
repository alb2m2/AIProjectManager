# /loop

## Qué hace
Ejecuta un prompt o slash command de forma recurrente a un intervalo definido. Claude se auto-despierta y repite la tarea. Si se omite el intervalo, Claude elige el ritmo automáticamente.

## Cuándo usarlo
- Para monitorear el estado de un deploy cada N minutos
- Para ejecutar una tarea repetidamente hasta que se cumpla una condición
- Para polling de servicios externos (CI, APIs, logs)
- Para tareas de mantenimiento periódico dentro de una sesión

## Uso
```
/loop 5m /verify
/loop 10m check if the deploy finished
/loop                    # Claude elige el intervalo (self-paced)
```

## Formato de intervalo
- `30s` — 30 segundos
- `5m` — 5 minutos
- `1h` — 1 hora

## Diferencia con /schedule
| `/loop` | `/schedule` |
|---------|-------------|
| Corre dentro de la sesión activa | Corre como agente remoto (cron) |
| Para cuando cierras Claude | Persiste aunque cierres Claude |
| Ideal para polling de sesión | Ideal para tareas recurrentes permanentes |

## Notas
- No usar para tareas que el harness ya trackea — Claude se re-invoca automáticamente cuando terminan
- Para loops sin prompt del usuario, usa el sentinel `<<autonomous-loop-dynamic>>`
