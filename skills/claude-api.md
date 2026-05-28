# /claude-api

## Qué hace
Skill especializado para construir, debuggear y optimizar aplicaciones que usan la Claude API (Anthropic SDK). Incluye conocimiento profundo de prompt caching, tool use, streaming, batch API, y migración entre versiones de modelos.

## Cuándo se activa automáticamente
Claude lo usa sin que lo invoques cuando:
- El código importa `anthropic` o `@anthropic-ai/sdk`
- Se trabaja en features de Claude (caching, thinking, tool use, batch, files, citations)
- Se pregunta sobre modelos Opus/Sonnet/Haiku
- Se migra código entre versiones de modelos (4.5 → 4.6 → 4.7)

## Cuándo invocarlo manualmente
```
/claude-api
```
- Para empezar un proyecto nuevo con la Claude API
- Para optimizar prompt caching (cache hit rate)
- Para debuggear respuestas inesperadas de la API
- Para migrar a un modelo más nuevo

## Modelos actuales (2026)
| Modelo | ID |
|--------|-----|
| Opus 4.7 | `claude-opus-4-7` |
| Sonnet 4.6 | `claude-sonnet-4-6` |
| Haiku 4.5 | `claude-haiku-4-5-20251001` |

## Notas
- Siempre incluye prompt caching en apps nuevas
- No aplica para código que usa `openai` SDK u otro provider
