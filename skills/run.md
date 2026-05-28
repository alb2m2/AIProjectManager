# /run

## Qué hace
Lanza y controla la app del proyecto para ver un cambio funcionando en vivo. Detecta automáticamente el tipo de proyecto (CLI, server, TUI, Electron, browser) y usa el patrón de arranque correcto.

## Cuándo usarlo
- Para arrancar el servidor de desarrollo
- Para hacer un screenshot de la app
- Para confirmar visualmente que un cambio funciona
- Como paso previo a `/verify`

## Uso
```
/run
```

## Notas
- Busca primero un skill de proyecto (CLAUDE.md) que ya defina cómo arrancar
- Si no hay skill de proyecto, infiere el tipo por el stack (package.json, Dockerfile, etc.)
- Para proyectos como las homepages nginx: sirve el contenido estático localmente
