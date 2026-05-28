# /keybindings-help

## Qué hace
Ayuda a personalizar atajos de teclado de Claude Code editando `~/.claude/keybindings.json`. Soporta rebinding de teclas, chord bindings y cambio de tecla de submit.

## Cuándo usarlo
- Para cambiar la tecla de submit (default: Enter)
- Para añadir shortcuts de chord (ej. Ctrl+K Ctrl+C)
- Para rebindear cualquier acción de Claude Code
- Para resolver conflictos de keybindings con el IDE

## Uso
```
/keybindings-help
```

## Ejemplos de peticiones
```
"change submit to Shift+Enter"
"add a chord shortcut Ctrl+K Ctrl+R to restart"
"rebind Ctrl+C to cancel without exiting"
```

## Archivo
`~/.claude/keybindings.json` — global, aplica en todos los proyectos
