# /review

## Qué hace
Revisa un Pull Request completo: lee todos los commits del branch, analiza los cambios y produce un resumen con hallazgos de correctitud, diseño y posibles problemas.

## Cuándo usarlo
- Para revisar un PR antes de hacer merge
- Para obtener contexto rápido de lo que hace un PR de otra persona
- Como preparación antes de una code review manual

## Uso
```
/review
/review 42        # PR número 42 de GitHub
```

## Diferencia con /code-review
| `/review` | `/code-review` |
|-----------|----------------|
| Revisa el PR completo (todos los commits) | Revisa el diff local actual |
| Foco en correctitud y diseño | Foco en bugs, simplificación, eficiencia |
| Puede apuntar a PR# de GitHub | Opera sobre el working tree |

## Notas
- Necesita acceso a GitHub (`gh` CLI configurado) para PRs remotos
- Sin número de PR, revisa el branch local actual
