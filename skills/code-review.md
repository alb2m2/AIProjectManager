# /code-review

## Qué hace
Revisa el diff actual del branch en busca de bugs, simplificaciones y mejoras de eficiencia. Puede postear los hallazgos como comentarios inline en un PR o aplicarlos directamente al código.

## Cuándo usarlo
- Antes de hacer push de un cambio importante
- Para auditar un PR existente de GitHub
- Cuando quieres una segunda opinión automatizada sobre el código

## Opciones

| Flag | Descripción |
|------|-------------|
| (sin flags) | Revisión estándar, resultado como texto |
| `--comment` | Postea hallazgos como comentarios inline en el PR |
| `--fix` | Aplica los hallazgos directamente al working tree |
| `low` / `medium` | Menos hallazgos, alta confianza |
| `high` / `max` | Cobertura amplia, puede incluir hallazgos inciertos |
| `ultra` | Revisión profunda multi-agente en la nube (más lenta, más cara) |
| `ultra <PR#>` | Revisión ultra de un PR específico de GitHub |

## Ejemplos
```
/code-review
/code-review high
/code-review ultra
/code-review ultra 42
/code-review --fix
/code-review --comment
```

## Notas
- `ultra` sin número de PR revisa el branch local (no necesita remote de GitHub)
- `/ultrareview` es un alias deprecated — usar `/code-review ultra`
- `/simplify` es equivalente a `/code-review --fix`
