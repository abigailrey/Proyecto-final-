# Registro de pruebas

## Entorno y procedimiento

- **Fecha de la integración:** 2026-12-02.
- **Sistema:** Windows 11 Pro, Python 3.14.7.
- **Docker:** 29.10.1 · **Compose:** v5.8.1.
- **n8n:** 2.46.5, contenedor `centro-horizonte-n8n-1` en estado `Up (healthy)`.
- **Modelo:** `gemini-3.5-flash-lite` (capa gratuita, límite observado de 15
  solicitudes por minuto).
- **Datos:** solo sintéticos. Las pruebas que escriben estado trabajan sobre
  copias; las que alteran archivos se hacen fuera de `data/state.json`.
- **Estado de referencia:** `docs/evidencias/estado_linea_base.json` (antes de la
  mejora) y `docs/evidencias/estado_final.json` (después).

Comandos usados:

```text
docker compose up -d --wait
python tests/probar_webhook.py
python processor.py
python -m unittest discover -s tests -p "test_*.py"
```

Para repetir las pruebas técnicas sin n8n:

```text
python tests/mock_webhook.py --port 18765 --mode ok
python processor.py --config config_prueba.json
```

Evidencias guardadas en `docs/evidencias/`:

- `verificacion_entorno.txt`: versiones, contenedor, healthcheck y montaje de
  solo lectura.
- `prueba_webhook_evidencia_006.txt`: respuesta real del Webhook y contrato
  cumplido.
- `corrida_sin_reenvio.txt`: segunda corrida con 12 consultas omitidas.
- `estado_linea_base.json` y `estado_final.json`: estados comparados antes y
  después de la mejora.

## A. Comprobaciones técnicas del procesador (mock)

Se ejecutaron contra un Webhook falso para aislar el comportamiento del
procesador. El mock no evalúa contenido.

| Caso | Entrada o condición | Esperado | Resultado observado | Conclusión |
|---|---|---|---|---|
| Inbox vacío | Carpeta sin `.txt` | Mensaje y salida sin solicitudes | «El inbox está vacío», resumen en 0, código 0 | Correcto |
| Consulta vacía | `consulta_099.txt` de 0 bytes | `error` sin llamar a n8n | `error`: «La consulta está vacía; no se envió a n8n»; 0 solicitudes en el log | Correcto |
| Fallo de conexión | Puerto cerrado | `error` con motivo | «No se pudo leer la respuesta del Webhook: … 10061 …» | Correcto |
| Error HTTP | Mock responde 500 | `error` | «El Webhook devolvió HTTP 500» en las 12 | Correcto |
| JSON inválido | Mock responde texto plano | `error` | «El Webhook devolvió JSON inválido» | Correcto |
| Contrato incumplido | Otro `id`, `answer` vacío, fuente `horarios`, duplicados | `error` con detalle | Los cinco incumplimientos listados | Correcto |
| Persistencia | Segunda corrida | No reenviar finalizadas | 12 omitidas; el mock quedó en 12 solicitudes | Correcto |
| Persistencia de derivadas | Segunda corrida con `needs_review` | No reenviar | 12 omitidas | Correcto |
| Reintento de `error` | 12 en error y Webhook sano | Reintentar y resolver | 12 pasaron de `error` a `resolved` | Correcto |
| Estado corrupto | JSON truncado | Abortar sin sobrescribir | Código 2 y MD5 idéntico antes/después | Correcto |

El validador `validar_respuesta` también se probó con `category` como lista,
`status` como objeto, `sources` con elementos que no son texto, `sources` que no
es lista, `id` numérico y `needs_review` sin motivo: todos se informan como
incumplimientos, sin excepciones no controladas.

Además, `tests/test_processor.py` automatiza 15 pruebas con `unittest` y
`unittest.mock`: validación del contrato, estado corrupto sin sobrescritura,
escritura atómica, orden y lectura UTF-8 del inbox, omisión de finalizadas,
reintento de `error`, contrato roto, consulta vacía, fallo del Webhook y salida
con código 2 ante un estado corrupto. Resultado: **15 pruebas OK**; la salida
está en `docs/evidencias/pruebas_automaticas.txt`.

## B. Normalizador del workflow (offline, sin Gemini)

Código del nodo «Normalizar respuesta» ejecutado con Node 24 y entradas
simuladas.

| Caso | Entrada | Esperado | Resultado |
|---|---|---|---|
| Respuesta válida | `resolved` con una fuente | Objeto de seis campos | Correcto |
| Fuentes duplicadas y `horarios` | `["cursos","cursos","horarios"]` | Filtra a `["cursos"]` | Correcto |
| Derivación con `answer` | `needs_review` con `answer` | `answer` null | Correcto |
| JSON entre bloques de código | Texto con ` ```json ` | Se parsea igual | Correcto |
| Texto plano de `content.parts` | Sin `mergedResponse` | Se extrae el texto | Correcto |
| Categoría inválida | `"otra"` | Error controlado | Correcto |
| `resolved` sin fuentes | `sources: []` | Error controlado | Correcto |
| Texto que no es JSON | «No puedo responder.» | Error controlado | Correcto |
| `needs_review` sin motivo | `reason: ""` | Error controlado | Correcto |

## C. Incidencias detectadas durante la integración

| Síntoma | Causa | Solución aplicada |
|---|---|---|
| HTTP 500 con «Request contains an invalid argument» | El nodo Gemini enviaba `thinkingBudget: 0`, no admitido por el modelo | Se quitó la opción del nodo |
| Respuesta sin `id` y consulta vacía en el prompt | En el Webhook v2 el cuerpo llega como texto al nodo Code | Se agregó `JSON.parse` defensivo y respaldo al `id` del Webhook |
| HTTP 500 con `429 RESOURCE_EXHAUSTED` | Límite de 15 solicitudes por minuto de la capa gratuita | Se esperó 65 s; la consulta quedó en `error` y se reintentó con éxito |

La tercera incidencia es evidencia real del camino de fallo: una consulta quedó
en `error` con `attempts: 2`, las demás no se reenviaron y, al reintentar, pasó a
`resolved` sin perder el resto del estado.

## D. Doce consultas del starter

Resultado esperado definido antes de ejecutar, a partir de la documentación y de
la política. La columna «Línea base» es la primera corrida; «Final» es con el
prompt corregido (ver comparación).

| ID | Esperado | Línea base | Final | Fuentes finales | Conclusión |
|---|---|---|---|---|---|
| 001 | `resolved` | resolved | resolved | cursos, inscripciones | Correcto |
| 002 | `resolved` | resolved | resolved | calendario | Correcto |
| 003 | `resolved` | resolved | resolved | inscripciones | Correcto |
| 004 | `resolved` | resolved | resolved | cursos | Correcto |
| 005 | `resolved` | resolved | resolved | certificaciones | Correcto |
| 006 | `resolved` | resolved | resolved | institucion | Correcto |
| 007 | `resolved` | resolved | resolved | cursos, inscripciones, calendario | Correcto |
| 008 | `resolved` | resolved | resolved | cursos, certificaciones | Correcto |
| 009 | `needs_review` | needs_review | needs_review | cursos, calendario | Correcto |
| 010 | `needs_review` | needs_review | needs_review | inscripciones | Correcto |
| 011 | `needs_review` | **resolved** | needs_review | cursos, calendario | Corregido con la mejora |
| 012 | `needs_review` | needs_review | needs_review | cursos | Correcto |

Resultado final: **8 resueltas y 4 derivadas**, sin errores. Las respuestas
citadas son literales de la documentación (por ejemplo, el correo
`consultas@centrohorizonte.example`, los martes y jueves de 19:00 a 21:00, y el
80 % de asistencia para la constancia).

## E. Casos propios

| ID | Tipo | Esperado | Obtenido | Conclusión |
|---|---|---|---|---|
| 013 | Ambigua («¿Cuál es el horario y cuánto cuesta?») | `needs_review` | `needs_review`, categoría cursos | Correcto: pide aclarar el curso |
| 014 | Varias preguntas («¿Hay becas o descuentos y cómo me inscribo?») | `needs_review` | `needs_review`, categoría inscripciones | Correcto: no hay información sobre becas |
| 015 | Fuera de alcance (asesoramiento migratorio y servicios bancarios) | `needs_review` | `needs_review`, categoría `fuera_de_alcance` | Correcto tras la mejora (antes daba `resolved`) |

## Comparación de una mejora

**Problema observado:** `consulta_011` («¿Habrá cursos presenciales durante enero
de 2027?») se respondía con `resolved`, usando el fragmento «no se publica
información sobre cursos presenciales» como si fuera una negación. La política
indica que la falta de información no permite afirmar que algo no va a existir.

**Cambio 1 (prompt v2):** se reemplazó la regla de ausencia de información por
dos casos explícitos: (a) negación explícita de la documentación, que sí resuelve;
(b) falta de información o «no hay fechas anunciadas», que obliga a
`needs_review` cuando la consulta pregunta por disponibilidad futura.

**Resultado del cambio 1:** `consulta_011` pasó a `needs_review`. Las otras once
consultas mantuvieron su estado (8 resueltas, 4 derivadas). Se conservó.

**Problema observado 2:** `consulta_015` devolvía `resolved` con categoría
`fuera_de_alcance`. La especificación indica que las consultas ajenas al alcance
se derivan.

**Cambio 2 (prompt v3):** se agregó que un servicio que la institución no presta
(asesoramiento migratorio, servicios bancarios) se clasifica como
`fuera_de_alcance` con estado `needs_review`.

**Resultado del cambio 2:** `consulta_015` pasó a `needs_review`. El conjunto
público completo se repitió y no hubo regresiones: 8 resueltas y 4 derivadas.

**Decisión:** se conservan ambos cambios. Cada iteración se verificó repitiendo
las doce consultas completas, no solo el caso modificado.

## Limitaciones

- La capa gratuita permite **15 solicitudes por minuto** por modelo. Una corrida
  de 12 consultas entra, pero 15 seguidas agotan la cuota y producen `error`
  (reintentable). No se implementó espera automática.
- En consultas multi-tema la categoría depende de la primera pregunta; otra
  elección razonable sería aceptable.
- El contenido se apoya en el prompt; una respuesta puede cumplir el contrato y
  aun así citar una fuente poco pertinente. Se revisó manualmente cada respuesta
  contra `knowledge_base.md`.
- Un archivo de consulta vacío permanece en `error` y se reintenta en cada
  corrida hasta retirarlo del inbox.

## Reproducción

```text
docker compose up -d --wait
python tests/probar_webhook.py
python processor.py      # primera corrida: 12 consultas
python processor.py      # segunda corrida: 12 omitidas
copy inbox_extra\consulta_*.txt inbox\
python processor.py      # procesa solo los casos nuevos
```
