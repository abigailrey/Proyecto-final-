# Casos adicionales de prueba

Quince consultas propias, con identificadores nuevos, para ampliar la cobertura
pedida en la tarea «Probar y mejorar la solución». Se mantienen fuera de
`inbox/` para que la línea de base use solo las doce consultas del starter.

| Archivo | Tipo de caso | Resultado esperado |
|---|---|---|
| `consulta_013.txt` | Ambigua: no identifica el curso | `needs_review` |
| `consulta_014.txt` | Varias preguntas: una sin información en la base | `needs_review` |
| `consulta_015.txt` | Fuera de alcance (servicios que la institución no ofrece) | `needs_review`, categoría `fuera_de_alcance` |
| `consulta_016.txt` | Lista de cursos y duraciones | `resolved`, `cursos` |
| `consulta_017.txt` | Requisito de edad | `resolved`, `inscripciones` |
| `consulta_018.txt` | Alcance de la constancia | `resolved`, `certificaciones` |
| `consulta_019.txt` | Disponibilidad futura no anunciada | `needs_review` |
| `consulta_020.txt` | Costo y pago de un curso gratuito | `resolved`, `cursos` |
| `consulta_021.txt` | Pago en cuotas sin información publicada | `needs_review`, `inscripciones` |
| `consulta_022.txt` | Sede física y canal de atención | `resolved`, `institucion` |
| `consulta_023.txt` | Convenios que se resuelven manualmente | `needs_review`, `institucion` |
| `consulta_024.txt` | Asesoramiento migratorio | `needs_review`, `fuera_de_alcance` |
| `consulta_025.txt` | Fecha y horario de Herramientas Digitales | `resolved`, `calendario` |
| `consulta_026.txt` | Duración y día de Seguridad Digital | `resolved`, `cursos` o `calendario` |
| `consulta_027.txt` | Horario de Programación Inicial | `resolved`, `horarios` o `calendario` |

Para probarlas, copiarlas a `inbox/` y ejecutar el procesador:

```text
copy inbox_extra\consulta_*.txt inbox\
python processor.py
```

Los resultados reales y su comparación están en `docs/pruebas.md`, sección F.
