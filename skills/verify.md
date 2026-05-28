# /verify

## Qué hace
Lanza la app y la maneja para verificar que un cambio funciona como se espera. Observa el comportamiento real, no solo compila o pasa tests.

## Cuándo usarlo
- Después de un fix para confirmar que resolvió el problema
- Para validar cambios de UI/frontend antes de reportar como completado
- Para confirmar que una feature nueva funciona en el flujo real (golden path + edge cases)
- Para verificar un PR antes de aprobarlo

## Uso
```
/verify
```

## Notas
- Internamente usa el skill `/run` para levantar la app
- Si no puede abrir un browser (entorno headless), lo indica explícitamente
- Prefiere este skill a confiar solo en que los tests pasan
