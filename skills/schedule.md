# /schedule

## Qué hace
Crea, actualiza, lista y ejecuta agentes remotos programados con cron. Los agentes corren aunque Claude Code esté cerrado. También soporta ejecuciones únicas ("una vez a las 3pm").

## Cuándo usarlo
- Para tareas recurrentes permanentes (backups, reports, checks diarios)
- Para programar un agente que corra en un horario fijo
- Para una ejecución única en el futuro ("recordarme revisar X mañana")
- Para gestionar routines existentes (listar, editar, borrar)

## Uso
```
/schedule
```

## Ejemplos de peticiones
```
"run /verify every day at 9am"
"check the Gupta server health every hour"
"remind me to renew the ZeroSSL cert on 2026-08-01"
"list my scheduled routines"
"delete the daily-check routine"
```

## Diferencia con /loop
| `/schedule` | `/loop` |
|-------------|---------|
| Agente remoto, persiste | Dentro de la sesión activa |
| Sintaxis cron | Intervalo simple |
| Sobrevive al cierre de Claude | Para cuando cierras Claude |

## Notas
- Requiere conectividad para lanzar los agentes remotos
- Los routines se pueden ver y editar desde el panel de Claude
