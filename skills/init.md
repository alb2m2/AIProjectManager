# /init

## Qué hace
Analiza el codebase del directorio actual y genera un archivo `CLAUDE.md` con documentación del proyecto: estructura, stack, comandos útiles, convenciones y notas para Claude.

## Cuándo usarlo
- Al empezar a trabajar en un repo nuevo sin CLAUDE.md
- Al onboardear un proyecto de cliente sin documentación
- Para hacer snapshot de la arquitectura actual

## Uso
```
/init
```

## Qué genera
- Descripción del proyecto
- Estructura de directorios relevante
- Stack tecnológico detectado
- Comandos de desarrollo, build y test
- Convenciones del código
- Notas importantes para Claude

## Notas
- Si ya existe CLAUDE.md, lo actualiza en lugar de reemplazarlo
- Revisar siempre el output — puede incluir paths incorrectos o asumir cosas del stack
