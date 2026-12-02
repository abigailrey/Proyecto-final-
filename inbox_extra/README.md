# Casos adicionales de prueba

Tres consultas propias, con identificadores nuevos, para ampliar la cobertura
pedida en la tarea «Probar y mejorar la solución». Se mantienen fuera de
`inbox/` para que la línea de base use solo las doce consultas del starter.

| Archivo | Tipo de caso | Resultado esperado |
|---|---|---|
| `consulta_013.txt` | Ambigua: no identifica el curso | `needs_review` |
| `consulta_014.txt` | Varias preguntas: una sin información en la base | `needs_review` |
| `consulta_015.txt` | Fuera de alcance (servicios que la institución no ofrece) | `needs_review`, categoría `fuera_de_alcance` |

Para probarlas, copiarlas a `inbox/` y ejecutar el procesador:

```text
copy inbox_extra\consulta_01*.txt inbox\
python processor.py
```
