# Fixtures de prueba

Archivos que se usan para comprobar el comportamiento técnico del procesador.
No forman parte del inbox real: se copian o se referencian solo durante las
pruebas descritas en `docs/pruebas.md`.

| Archivo | Para qué sirve |
|---|---|
| `consulta_vacia.txt` | Consulta vacía (0 bytes): debe registrarse como `error` sin llamar a n8n |
| `estado_corrupto.json` | Estado con JSON inválido: el procesador debe abortar sin sobrescribirlo |
| `respuesta_invalida.json` | Ejemplo de respuesta que incumple el contrato, para comparar con la validación |

Reproducción:

```text
copy tests\fixtures\consulta_vacia.txt inbox\consulta_099.txt
python processor.py
del inbox\consulta_099.txt
```

```text
copy tests\fixtures\estado_corrupto.json data\state_corrupto.json
python processor.py --config config_corrupto.json
```
