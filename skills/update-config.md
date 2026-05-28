# /update-config

## Qué hace
Configura el harness de Claude Code editando `settings.json` o `settings.local.json`. Es el skill correcto para comportamientos automáticos ("siempre que X", "antes de cada Y"), permisos, variables de entorno y hooks.

## Cuándo usarlo
- Para añadir permisos de herramientas ("allow npm commands", "add bq permission")
- Para configurar hooks automáticos (pre/post tool call, on stop, etc.)
- Para mover permisos entre settings de proyecto y de usuario
- Para setear env vars (`DEBUG=true`, tokens, etc.)
- Para troubleshootear hooks que fallan

## Uso
```
/update-config
```

## Ejemplos de peticiones
```
"allow ssh commands without prompt"
"when claude stops, show a summary"
"set HOME_LAT=33.9308"
"move this permission to global settings"
"add a hook that runs npm test before commits"
```

## Notas
- Los comportamientos automáticos REQUIEREN hooks en settings.json — la memoria/preferencias de Claude no los ejecuta
- Usar `/config` para cambios simples de tema o modelo (no requiere este skill)
- `settings.local.json` = proyecto local (no se commitea), `settings.json` = proyecto compartido
