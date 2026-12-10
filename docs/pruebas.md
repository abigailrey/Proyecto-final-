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
- **Estado de referencia:** `docs/evidencias/estado_linea_base.json` (12 públicas
  antes de las mejoras), `estado_final.json` (12 públicas + 3 casos propios
  iniciales) y `estado_casos_extra_final.json` (27 consultas, estado definitivo).

Comandos usados:

```text
docker compose up -d --wait
python tests/probar_webhook.py
python bot.py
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
- `pruebas_automaticas.txt`: 23 pruebas automáticas (procesador y bot), todas OK.
- `corrida_casos_extra.txt`: primera corrida de los 15 casos propios.
- `corrida_casos_extra_prompt_v4.txt`: primer intento de corrección y regresión
  de `consulta_005`.
- `corrida_casos_extra_prompt_v5.txt`: repetición final tras corregir el prompt.
- `estado_casos_extra_linea_base.json` y `estado_casos_extra_final.json`:
  comparación de los casos propios antes y después.
- `estado_linea_base.json` y `estado_final.json`: estados de las 12 públicas
  antes y después de las primeras mejoras.
- `bot_prompt_v5.txt` y `bot_interactivo.txt`: pruebas reales del bot, en modo
  `--once` y en modo conversación.
- `prueba_pc_abigail_2026-12-06.txt`: transcripción de la prueba en la PC de
  Abigail (alta, bot, pruebas y procesador). Ver sección H.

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
con código 2 ante un estado corrupto. `tests/test_bot.py` agrega 8 pruebas del
formato y del manejo de errores del bot. En total: **23 pruebas OK**; la salida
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
| 009 | `needs_review` | needs_review | needs_review | inscripciones, calendario, cursos | Correcto |
| 010 | `needs_review` | needs_review | needs_review | inscripciones | Correcto |
| 011 | `needs_review` | **resolved** | needs_review | cursos, calendario | Corregido con la mejora |
| 012 | `needs_review` | needs_review | needs_review | cursos | Correcto |

Resultado final: **8 resueltas y 4 derivadas**, sin errores. Las respuestas
citadas son literales de la documentación (por ejemplo, el correo
`consultas@centrohorizonte.example`, los martes y jueves de 19:00 a 21:00, y el
80 % de asistencia para la constancia).

## E. Casos propios (15)

Resultados esperados definidos antes de ejecutar. «Línea base» es la primera
corrida con el prompt v3; «Final» es con el prompt v5 (ver comparación).

| ID | Tipo | Esperado | Línea base | Final | Conclusión |
|---|---|---|---|---|---|
| 013 | Ambigua: no identifica el curso | `needs_review` | needs_review | needs_review | Correcto: pide aclarar el curso |
| 014 | Becas y descuentos sin información | `needs_review` | needs_review | needs_review | Correcto: deriva |
| 015 | Servicios bancarios y migratorios | `needs_review`, `fuera_de_alcance` | needs_review | needs_review | Correcto tras la mejora |
| 016 | Lista de cursos y duraciones | `resolved`, `cursos` | resolved | resolved | Correcto: tres cursos y duraciones |
| 017 | Inscripción con 15 años | `resolved`, `inscripciones` | resolved | resolved | Correcto: requiere 16 años |
| 018 | Alcance de la constancia | `resolved`, `certificaciones` | resolved | resolved | Correcto: no es título universitario |
| 019 | Clases presenciales en verano | `needs_review` | needs_review | needs_review | Correcto: no está confirmado |
| 020 | Costo y pago de Programación Inicial | `resolved`, `cursos` | resolved | resolved | Correcto: es gratuito |
| 021 | Pago en cuotas sin información publicada | `needs_review`, `inscripciones` | **resolved** | needs_review | Corregido con el prompt v5 |
| 022 | Sede física y canal de atención | `resolved`, `institucion` | resolved | resolved | Correcto: no hay sede, solo correo |
| 023 | Convenios empresariales | `needs_review`, `institucion` | needs_review | needs_review | Correcto: se resuelven manualmente |
| 024 | Asesoramiento migratorio | `needs_review`, `fuera_de_alcance` | needs_review | needs_review | Correcto: fuera de alcance |
| 025 | Fecha y horario de Herramientas Digitales | `resolved`, `calendario` | resolved | resolved | Correcto: 5/4/2027, lunes 09:00–11:00 |
| 026 | Duración y día de Seguridad Digital | `resolved`, `cursos` o `calendario` | resolved | resolved | Correcto: 4 semanas, sábados 10:00–12:00 |
| 027 | Horario de Programación Inicial | `resolved`, `horarios` o `calendario` | resolved | resolved | Correcto: martes y jueves 19:00–21:00 |

Resultado final de los 15 casos: **8 resueltos y 7 derivados**. El estado
completo (12 públicas + 15 propias) queda en
`docs/evidencias/estado_casos_extra_final.json`: 16 `resolved` y 11
`needs_review`.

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

**Problema observado 3:** `consulta_021` («¿Se puede pagar en cuotas un curso que
tenga costo?») se respondía `resolved` con el texto «No hay información publicada
sobre pagos en cuotas». Es una falta de información, no una negación, y la
consulta pregunta por una posibilidad. Debía derivarse.

**Cambio 3 (prompt v4):** se agregó el ejemplo de pagos en cuotas a la regla de
ausencia de información. `consulta_021` pasó a `needs_review`, pero al repetir el
conjunto público `consulta_005` («¿Cómo consigo la constancia digital?») pasó a
`needs_review` por la mención de «casos administrativos excepcionales». Fue una
regresión: el procedimiento normal sí está documentado. La salida está en
`docs/evidencias/corrida_casos_extra_prompt_v4.txt`.

**Cambio 4 (prompt v5):** se agregó una regla sobre casos excepcionales: la
mención de atención humana para excepciones no convierte en `needs_review` una
consulta sobre el procedimiento normal. Se repitieron las doce públicas y los
quince casos propios: `consulta_005` volvió a `resolved`, `consulta_021` quedó en
`needs_review` y no hubo otras regresiones.

**Decisión:** se conservan los cambios 1, 2 y 4; el cambio 3 se mantiene solo con
la corrección del cambio 4. Cada iteración se verificó repitiendo el conjunto
completo, no solo el caso modificado.

## F. Bot de terminal

Además del procesador por lotes, `bot.py` permite conversar en la terminal. Envía
la consulta al mismo Webhook y muestra la respuesta o el aviso de derivación.

| Prueba | Entrada | Resultado observado |
|---|---|---|
| Consulta resuelta | «¿Qué cursos ofrece el Centro Horizonte y cuánto duran?» | Los tres cursos con sus duraciones y `Fuentes: cursos` |
| Consulta derivada | «¿Hay becas o descuentos para los cursos?» | «Derivo tu consulta al área humana» y el motivo |
| Contrato inválido | Mock con `id` distinto | Mensaje de error, sin respuesta inventada |
| Fallo del Webhook | Mock con HTTP 500 | «No pude comunicarme con el servicio…» |
| Consulta vacía | Solo espacios | No llama a n8n |

Las pruebas del bot están automatizadas en `tests/test_bot.py` (8 pruebas). El
total del proyecto es **23 pruebas automáticas**, todas OK. Las conversaciones se
registran en `data/terminal_log.jsonl`, que está ignorado por git.

## G. Alta automática desde un clon limpio

`preparar.py` automatiza la puesta en marcha: comprueba Docker, levanta n8n, crea
`config.json`, guarda la credencial de Gemini, importa el workflow, lo activa y
espera a que el Webhook responda.

Se verificó con un clon limpio del repositorio en una carpeta temporal y un
proyecto Docker aparte (`ch-alta`, puerto 5682) para no interferir con el entorno
real. La salida completa está en `docs/evidencias/alta_automatica.txt`.

| Paso | Situación | Resultado observado |
|---|---|---|
| 1 | Primera ejecución, sin cuenta local de n8n | n8n arranca y el script se detiene pidiendo crear la cuenta |
| 2 | Cuenta creada; ejecución con la clave de Gemini | Credencial guardada, workflow importado y activo, consulta real resuelta |
| 3 | Tercera ejecución con `--sin-clave` | Conserva el workflow y la credencial; el bot sigue respondiendo |
| 4 | Bot en el clon recién preparado | Tres cursos con duraciones y `Fuentes: cursos` |
| 5 | Pruebas automáticas del clon | 23 pruebas OK |
| 6 | Consulta sin información tras la tercera ejecución | Deriva al área humana y mantiene la credencial |

Durante la prueba aparecieron dos fallas del propio script, ya corregidas:

- La verificación posterior al reinicio llegaba antes de que n8n registrara la
  URL de producción y devolvía 404. Ahora se consulta la URL hasta que responde
  como Webhook activo (`esperar_webhook`).
- Una segunda ejecución sin clave volvía a importar el workflow sin credencial y
  la perdía. Ahora, si el workflow ya existe y no hay clave nueva, se conserva.

La clave de Gemini nunca se escribe en el repositorio: se pasa al contenedor, se
importa cifrada y el archivo temporal se elimina.

## H. Prueba en la PC de Abigail (6/12)

Abigail clonó el repositorio en su PC y repitió el alta y el uso. La transcripción
de la captura compartida en Discord está en
`docs/evidencias/prueba_pc_abigail_2026-12-06.txt`.

| Prueba | Resultado observado |
|---|---|
| `preparar.py` | Actualizó el workflow existente, lo activó y la consulta real respondió |
| Bot: consulta resuelta | Tres cursos con duración y `Fuentes: cursos` |
| Bot: consulta derivada | «Derivo tu consulta al área humana», motivo y fuentes |
| Bot: comandos técnicos | Los derivó como fuera de alcance, con fuente `institucion` |
| `unittest` | 23 pruebas OK en 0.011 s |
| `processor.py` | La captura muestra 001–008: 001–006 y 008 `resolved`; 007 `error` HTTP 500 (intento 1) |

La `007` quedó en `error` por un HTTP 500. El procesador siguió con las demás y no
la marcó `needs_review`: es el comportamiento esperado ante un fallo técnico y
queda reintentable en la próxima corrida. La captura se corta en la 008, así que
no se transcribieron las consultas 009–012.

El 10/12 el equipo confirmó que el mismo procedimiento funcionó en las tres PC.
En `docs/evidencias/` está transcrita solo la captura de Abigail; las otras dos
corridas no tienen captura adjunta.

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
git clone https://github.com/abigailrey/Proyecto-final-.git
cd Proyecto-final-
python preparar.py        # la primera vez pide crear la cuenta local de n8n
python preparar.py        # luego pide la clave de Gemini y deja todo activo
python tests/probar_webhook.py
python bot.py             # conversación por terminal; 'salir' para terminar
python bot.py --once "¿Qué cursos ofrece el Centro Horizonte?"
python processor.py       # primera corrida: 12 consultas
python processor.py       # segunda corrida: 12 omitidas
copy inbox_extra\consulta_*.txt inbox\
python processor.py       # procesa los casos propios
python -m unittest discover -s tests -p "test_*.py"
```
