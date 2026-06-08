# Skill: /lunara-exempt

Agrega o elimina un usuario del set `EXEMPT_USERS` en el cron de plan enforcement de Lunara.
Los usuarios exentos no reciben límites de streams/bitrate (ni Basic fallback).

## Uso

```
/lunara-exempt add <username>
/lunara-exempt remove <username>
/lunara-exempt list
```

## Ejemplos

```
/lunara-exempt add gochito
/lunara-exempt remove kawaman
/lunara-exempt list
```

## Qué hace

1. SSH a `matamoros-local`
2. Lee `/home/amatamoros/lunara/enforce_plans.py`
3. Modifica el set `EXEMPT_USERS` según el subcomando
4. Ejecuta el script inmediatamente para aplicar el cambio

## Archivo

`/home/amatamoros/lunara/enforce_plans.py` — línea con `EXEMPT_USERS = {...}`

## Instrucciones para Claude

Cuando el usuario invoque `/lunara-exempt`:

1. Parsea el subcomando (`add` / `remove` / `list`) y el username del argumento
2. SSH a `matamoros-local`, lee `enforce_plans.py`
3. Encuentra la línea `EXEMPT_USERS = {`
4. Para `add`: agrega el username al set si no está
5. Para `remove`: elimina el username del set
6. Para `list`: muestra los usuarios actuales sin modificar nada
7. Escribe el archivo modificado de vuelta al servidor
8. Ejecuta `python3 ~/lunara/enforce_plans.py` para aplicar inmediatamente
9. Confirma al usuario qué cambió
