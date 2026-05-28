# /security-review

## Qué hace
Revisa todos los cambios pendientes del branch actual buscando vulnerabilidades de seguridad: inyecciones, credenciales expuestas, permisos incorrectos, dependencias inseguras, etc.

## Cuándo usarlo
- Antes de hacer push de código que maneja autenticación, tokens, o datos de usuario
- Al añadir endpoints nuevos o cambiar lógica de permisos
- Para auditar código que toca el stack de red o Docker configs

## Uso
```
/security-review
```

## Qué busca
- OWASP Top 10 (SQL injection, XSS, CSRF, etc.)
- Credenciales o tokens hardcodeados
- Permisos demasiado amplios en Docker / archivos
- Dependencias con CVEs conocidos
- Exposición involuntaria de servicios
