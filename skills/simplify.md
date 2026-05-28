# /simplify

## Qué hace
Revisa el diff actual y aplica directamente los fixes encontrados al working tree. Equivalente a `/code-review --fix`.

## Cuándo usarlo
- Cuando quieres que Claude revise Y corrija en un solo paso
- Para limpiar código después de una sesión de desarrollo rápido
- Refactor ligero automatizado

## Uso
```
/simplify
```

## Notas
- Es un shortcut de `/code-review --fix`
- Modifica archivos directamente — revisar el diff después con `git diff`
