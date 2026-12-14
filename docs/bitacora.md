# Bitácora del equipo — Centro Horizonte

Esta bitácora registra lo que hicimos y lo que quedó como evidencia: cómo
instalamos el proyecto, qué probamos cada día, qué preguntas agregamos, cómo
fuimos mejorando el uso de la IA y qué aprendimos en el camino. No completamos
huecos con suposiciones: cuando algo no quedó respaldado por un archivo o una
salida de terminal, lo contamos a nivel general.

La versión final de este documento fue **reescrita con IA** (DeepSeek y OpenCode)
a partir de las notas, el repositorio y las evidencias del equipo, para darle un
formato profesional, legible y claro. Los hechos, números, commits y errores se
contrastaron con el repositorio; esta versión queda a revisión del equipo antes
de la entrega.

## 1. Equipo y forma de trabajo

El equipo lo formamos **Abigail Rey, Alejo Fernández y Estela Barreto**. Al
principio anotamos un reparto tentativo para ordenarnos, pero el trabajo real no
fue por compartimentos: entre los tres pasamos por el diseño, el código, el
workflow, el prompt, las pruebas, la documentación y la revisión. Si uno estaba
con el procesador, otro probaba el workflow; si uno revisaba el prompt, los demás
corrían las consultas. Las responsabilidades fueron rotando y las decisiones se
tomaron en conjunto.

La nota es una sola para el equipo y en la defensa pueden preguntar a cualquiera,
así que cada uno tuvo que entender también el trabajo de los demás.

El canal de Discord fue el centro de la coordinación. Arrancábamos con un mensaje
corto: qué había quedado pendiente, qué iba a hacer cada uno y qué necesitaba de
los demás. Al cerrar, quien terminaba último dejaba el estado: qué se había
probado, qué había fallado y qué quedaba para el día siguiente. También
revisábamos el trabajo de los demás antes de darlo por bueno: un frente lo miraba
uno, otro lo miraba otro, y después rotábamos.

Acuerdos que quedaron fijados:

- Entrega el **15 de diciembre de 2026**; el repositorio se congela el 14.
- Toda decisión técnica se anota acá con su motivo, no solo se conversa.
- Nada de claves, `config.json` real ni `data/state.json` en el repositorio.
- La clave de Gemini es personal: se carga en n8n y no se pasa por chat.
- Antes de dar algo por terminado, se ejecuta y se muestra la salida.
- Si la IA propone algo, se prueba; si no funciona, se descarta y se cuenta.
- **Si no está en un archivo o en una salida de terminal, no se anota como
  hecho.**

## 2. Cómo instalamos el proyecto

Antes de escribir código preparamos el entorno. Estos son los pasos que seguimos
y que después quedaron automatizados en `preparar.py`:

1. **Starter y lectura previa.** Descargamos y extrajimos el starter. Leímos el
   `README`, la `especificacion_tecnica.md`, la `guia_de_inicio.md` y los
   `criterios_evaluacion.md` antes de tocar nada.
2. **Docker.** Instalamos Docker Desktop con Compose v2 y verificamos que
   respondieran `docker --version` y `docker compose version`.
3. **n8n.** Levantamos el stack con `docker compose up -d --wait` y confirmamos
   con `docker compose ps` que el contenedor `centro-horizonte-n8n-1` quedara
   `Up (healthy)`, con n8n `2.46.5` en `127.0.0.1:5678`.
4. **Cuenta local.** Abrimos <http://localhost:5678> y creamos la cuenta local de
   n8n (es distinta de la cuenta de Google). La primera vez `preparar.py` se
   detiene justo acá y pide volver a ejecutar.
5. **Credencial de Gemini.** Creamos una credencial “Google Gemini(PaLM) Api
   account” con la clave personal y comprobamos que conectara. La clave no se
   escribe en el repositorio: se guarda cifrada dentro de n8n.
6. **Documentación montada.** Verificamos que `knowledge_base.md` estuviera
   disponible en `/files/knowledge/knowledge_base.md` y montado en solo lectura.
7. **Workflow.** Importamos `workflow.json`, seleccionamos la credencial y lo
   activamos. Después automatizamos esto con `preparar.py`.
8. **Configuración y primera consulta.** Copiamos `config.example.json` a
   `config.json`, apuntamos al Webhook de producción y probamos con
   `python tests/probar_webhook.py`.
9. **Uso y pruebas.** Corrimos `processor.py`, `bot.py` y las pruebas
   automáticas. El paso a paso para repetirlo está en `docs/guia-uso.md`.

Lo que aprendimos en la instalación: la cuenta local de n8n no es la de Google;
el workflow tiene que estar **activo** para que responda la URL de producción
(si no, da 404); la credencial se elige en el nodo Gemini; y el montaje de
`knowledge/` en solo lectura evita que el contenedor modifique la base.

## 3. Uso de IA: DeepSeek y OpenCode

### Herramientas y alcance

El desarrollo se apoyó en dos herramientas:

- **DeepSeek**, como modelo de lenguaje para razonar, proponer diseños, escribir
  código, revisar documentación y redactar.
- **OpenCode**, como entorno de agente que permite leer y editar archivos del
  repositorio, ejecutar comandos y correr las pruebas desde la misma sesión.

Con esas herramientas se escribieron el código (`processor.py`, `bot.py`,
`preparar.py` y las pruebas), el workflow, el prompt y la documentación, incluida
esta bitácora. **Gemini** es distinto: es el modelo que usa el producto en tiempo
de ejecución, no la herramienta con la que se desarrolló.

### Por qué elegimos IA

La decisión estuvo relacionada con **capacidad y facilidad**, no con reemplazar
el criterio del equipo. La IA permitía iterar rápido, comparar alternativas de
diseño, escribir código repetitivo, detectar inconsistencias entre documentos y
mantener un formato parejo en todo el repositorio. También facilitaba explicar y
corregir en lenguaje natural lo que ya habíamos decidido. El equipo puso el
contexto, el criterio y la verificación: la IA fue un par técnico y un redactor,
no quien tomó las decisiones.

### Cómo fuimos aprendiendo a usarla

Al principio le pedíamos código y respuestas directas. Con los días fuimos
cambiando la forma de trabajar:

- **Preguntar antes de escribir.** Le pedimos que explicara el starter, el
  contrato de seis campos y el recorrido de una consulta. Recién después
  empezamos a generar código.
- **Dar contexto.** Le pasábamos el archivo, el error completo y lo que
  esperábamos, en lugar de preguntar “arreglalo” sin más.
- **Pedir alternativas y motivos.** Comparar dos diseños o preguntar “¿por qué
  esta opción y no la otra?” nos ayudó a entender las decisiones.
- **Pedir pruebas y revisiones.** No solo código: también casos de prueba,
  revisión de enlaces, conteos y documentación.
- **Verificar siempre.** Cada propuesta se ejecutaba, se comparaba con
  `knowledge_base.md` y, si fallaba, se descartaba.
- **Usarla para entender.** Le pedimos que explicara los nodos de n8n, el
  `JSON.parse` del Webhook, por qué `error` no es `needs_review` y por qué
  `horarios` es categoría pero no fuente.

Preguntas que nos ayudaron a entender el sistema:

- ¿Qué diferencia hay entre `resolved`, `needs_review` y `error`?
- ¿Por qué el `id` lo inyecta el Webhook y no el modelo?
- ¿Por qué no usamos RAG si el documento es chico?
- ¿Cómo probamos sin gastar la cuota de Gemini? (con el mock)
- ¿Qué pasa si el estado está corrupto?
- ¿Por qué un 429 no es una derivación?
- ¿Por qué el workflow activo a veces tarda en responder?

### Seguridad, ética y gobernanza

Estas consideraciones estuvieron presentes desde el primer día:

| Riesgo | Control aplicado |
|---|---|
| Secretos y credenciales | La clave se pide con `getpass`, se guarda cifrada dentro de n8n y nunca se escribe en el repositorio, el prompt ni las capturas. `config.json`, `data/` y `.env` están fuera de git. |
| Datos personales | Solo se usaron datos sintéticos y una institución ficticia; no se procesó información real. |
| Alucinaciones o respuestas sin respaldo | El prompt limita la respuesta a la base documental, el validador exige el contrato y las fuentes, y lo que no está documentado se deriva a revisión humana. |
| Decisiones y responsabilidad | La IA propone; el equipo decide, ejecuta y verifica. Cada propuesta se probó y, si fallaba, se descartó y quedó registrada. |
| Alcance y superficie de ataque | Sin RAG, agentes, base de datos, correo, interfaz gráfica ni despliegue público. n8n corre local, con la documentación montada en solo lectura. |
| Transparencia | La bitácora declara qué herramientas se usaron, para qué, con qué controles y qué se descartó. |
| Reproducibilidad | Evidencias, pruebas automáticas y alta automática desde un clon limpio; el entorno se verificó varias veces. |

En lo ético, la regla fue no delegar el juicio: la IA no decide derivaciones, no
inventa datos y no firma la revisión. En gobernanza, las decisiones quedaron en
el repositorio, la revisión fue cruzada y la nota es grupal, así que los tres
tenemos que poder explicar cualquier artefacto.

### Verificación y límites

Ninguna salida de IA se aceptó por confianza. Cada cambio se ejecutó, se comparó
con la base documental y se repitió el conjunto completo cuando tocamos el
prompt. Las 23 pruebas automáticas y las corridas reales contra n8n y Gemini
quedaron como evidencia. Los descartes más claros fueron el `thinkingBudget` que
el modelo rechazaba, el cuerpo del Webhook que llegaba como texto y el prompt v4
que arreglaba la `021` pero rompía la `005`.

### Esta bitácora

La versión final de esta bitácora fue **reescrita con DeepSeek y OpenCode** para
que tuviera un formato profesional, legible y claro. Se conservaron los hechos,
los números, los commits y los errores; se ordenó la redacción y se eliminaron
repeticiones. El contenido factual se contrastó con el repositorio y las
evidencias, y esta versión queda a revisión del equipo antes de la entrega.

## 4. Línea de tiempo

### 1/12 — Entender el starter y dejar la base

Leímos la consigna y el starter. Separamos lo que venía resuelto de lo que
teníamos que construir y armamos la carpeta `centro-horizonte/` sin tocar el
material de la cátedra.

**Qué hicimos.** Esa misma tarde quedó el esqueleto de `processor.py`: lectura de
`config.json`, recorrido del inbox en orden, validación del contrato de seis
campos, escritura atómica del estado y manejo de los casos técnicos (consulta
vacía, estado corrupto, fallo del Webhook). Para probarlo sin Docker escribimos
`tests/mock_webhook.py`. También dejamos `docs/diseno.md` con el recorrido de
datos y los primeros tres casos propios: una consulta ambigua, una de varias
partes y una fuera de alcance.

**Qué decidimos.** Python no clasifica ni redacta: eso queda del lado de n8n y
Gemini. La comunicación con el Webhook se hace solo con `call_n8n`, la función
del starter, para no tener dos caminos hacia el mismo lugar. Descartamos RAG,
embeddings y que Python llamara directo a Gemini: la consigna pide el modelo
integrado desde n8n y una base vectorial no sumaba puntos.

**Qué nos costó.** Docker no estaba disponible en el equipo donde trabajábamos,
así que avanzamos con el mock. También apareció un detalle chico: todos los
`.txt` del inbox terminan en salto de línea, por eso la consulta vacía se detecta
con `.strip()`.

**Cómo lo verificamos.** Corrimos el procesador contra el mock con respuestas
válidas, con un `id` distinto, con JSON roto y con HTTP 500. El estado quedó como
esperábamos en todos los casos.

**IA.** DeepSeek y OpenCode revisaron el starter, propusieron el diseño y
generaron el primer esqueleto del procesador, el mock y la documentación. Lo
generado se leyó, se ejecutó y se corrigió. De esa revisión salieron el manejo de
la consulta vacía y la decisión de no sobrescribir un estado corrupto.

### 2/12 — Instalar el entorno y hacer la primera consulta real

Arrancamos con Docker instalado. Verificamos las versiones, levantamos el stack y
confirmamos que el contenedor quedara `Up (healthy)` con n8n `2.46.5`.

**Qué hicimos.** Creamos la cuenta local de n8n y la credencial de Gemini.
Confirmamos que la base documental estaba montada en solo lectura. Después
armamos `workflow.json` con siete nodos: Webhook, lectura del archivo, extracción
de texto, armado del prompt, Gemini, normalización y respuesta.

**Qué decidimos.** El prompt no se escribe a mano dentro del JSON: vive en
`tools/prompt.txt` y `tools/build_workflow.py` lo embebe en el workflow. Para
Gemini usamos el nodo `googleGemini` con `simplify` e `includeMergedResponse`,
después de leer el código del nodo dentro del contenedor: así el texto queda en
un campo estable. El `id` lo inyecta el Webhook en el normalizador; no confiamos
en que el modelo lo repita.

**Qué nos costó.** El nodo Gemini traía un límite de salida bajo y las respuestas
se cortaban; lo subimos. También apareció un aviso del nodo de archivos sobre
`/home/node`, que no aplicaba porque el compose limita el acceso a
`/files/knowledge`.

**Cómo lo verificamos.** Revisamos la descripción real de cada nodo dentro del
contenedor, validamos la sintaxis del código de los nodos y probamos el
normalizador con respuestas válidas e inválidas. La primera consulta real con
`tests/probar_webhook.py` salió bien: `institucion`, `resolved` y la fuente
correcta.

**IA.** El prompt y el JSON se generaron con DeepSeek y OpenCode. El primer diseño
usaba `simplify: false`; lo descartamos al comprobar que con `simplify: true` e
`includeMergedResponse` el resultado era más estable.

### 2/12 — Línea de base, más preguntas y primer ajuste del prompt

Corrimos las doce consultas del starter y obtuvimos la línea de base: **9
resueltas y 3 derivadas**. La segunda corrida omitió las doce, sin hacer una sola
solicitud nueva.

**Qué corregimos.** La `011` (“¿Habrá cursos presenciales en enero de 2027?”)
usaba “no se publica información” como si fuera una negación. Agregamos al prompt
la distinción entre negación explícita y falta de información. Después apareció
la `015`, que pedía servicios bancarios y migratorios: la institución no los
presta, así que agregamos la regla de `fuera_de_alcance`. Con las dos mejoras el
conjunto quedó en **8 resueltas y 4 derivadas**, que era lo esperado antes de
ejecutar.

**Qué nos costó.** Tres fallas técnicas reales. La primera, un HTTP 500 con
“Request contains an invalid argument”: el nodo enviaba `thinkingBudget: 0` y el
modelo no lo admite; lo quitamos. La segunda, respuestas sin `id` y con la
pregunta vacía: en esta versión de n8n el cuerpo llega como texto al nodo Code,
así que agregamos un `JSON.parse` defensivo y un respaldo con el `id` del
Webhook. La tercera, un `429 RESOURCE_EXHAUSTED`: la capa gratuita permite 15
solicitudes por minuto; esperamos 65 segundos y el reintento resolvió la consulta
que había quedado en `error`.

**Qué decidimos.** Un fallo de Gemini o de n8n no es una derivación: Python lo
guarda como `error`, con `attempts` y el detalle. Si lo hubiéramos mandado a
`needs_review`, habríamos escondido un problema técnico detrás de una decisión de
negocio. También decidimos repetir **todo** el conjunto cada vez que tocábamos el
prompt, no solo el caso que estábamos mirando.

**Cómo lo verificamos.** Comparamos cada respuesta con `knowledge_base.md`, una
por una, y guardamos los estados antes y después en
`docs/evidencias/estado_linea_base.json` y `estado_final.json`.

**IA.** DeepSeek y OpenCode generaron el prompt y los nodos. Cada cambio se probó
contra Gemini real. La IA propuso el primer diseño con `thinkingBudget`; la
ejecución lo rechazó y lo descartamos.

### 2/12 — Agregar preguntas, bot y pruebas

La consigna pedía ampliar la cobertura, así que pasamos de 3 a 15 casos propios.
Los primeros tres (`013`–`015`) ya estaban; después agregamos doce más
(`016`–`027`) para cubrir las siete categorías, consultas ambiguas, falta de
información, temas fuera de alcance, requisitos, constancias y horarios.

**Cómo elegimos las preguntas.** Cada caso se pensó para probar una regla de la
política, no solo el formato JSON. Antes de ejecutar anotamos el resultado
esperado; la tabla quedó en `inbox_extra/README.md` y en `docs/pruebas.md`. Eso
nos permitió comparar después y detectar si el modelo se desviaba.

**Qué agregamos.** `bot.py`, con modo conversación (`python bot.py`) y una sola
consulta (`--once`). Muestra la respuesta con sus fuentes o el aviso “Derivo tu
consulta al área humana”, y registra la conversación en
`data/terminal_log.jsonl`, ignorado por git. También sumamos 8 pruebas del bot:
el total subió a **23 pruebas automáticas**.

**Qué corregimos.** La `021` (“¿Se puede pagar en cuotas?”) se respondía
`resolved` usando “no hay información publicada” como si fuera una negación.
Agregamos el ejemplo al prompt (v4). La `021` pasó a `needs_review`, pero al
repetir el conjunto público la `005` (“¿Cómo consigo la constancia digital?”)
también se derivó: la mención de “casos administrativos excepcionales” confundió
al modelo. Fue una regresión y la detectamos porque repetimos las doce completas.
Agregamos una regla sobre casos excepcionales (v5): la atención humana para
excepciones no convierte en derivación el procedimiento normal. La `005` volvió a
`resolved` y la `021` quedó derivada.

**Qué nos costó.** La cuota de Gemini: después de la regresión esperamos 70
segundos antes de repetir el conjunto para no mezclar resultados con errores 429.
También ordenamos las corridas: primero las doce públicas, después las quince
propias, y nunca dos tandas seguidas sin esperar.

**Cómo lo verificamos.** Corrimos los 15 casos contra n8n y Gemini reales y
comparamos los estados antes y después. Resultado: 12 públicas con 8 resueltas y
4 derivadas; 15 propias con 8 resueltas y 7 derivadas; 27 en total, 16 `resolved`
y 11 `needs_review`, sin errores. Las 23 pruebas pasaron.

**IA.** DeepSeek y OpenCode generaron el bot, los casos y los cambios de prompt.
Lo que no delegamos fue la verificación: cada cambio se ejecutó, se comparó
contra la base y se repitió el conjunto completo. El prompt v4 sin la regla de
casos excepcionales se descartó porque rompía la `005`.

### 2/12 — Publicar el repositorio y probar desde cero

Inicializamos el repositorio en `main`, agregamos el remoto y publicamos el
proyecto completo. Después clonamos en una carpeta temporal vacía y seguimos el
README como si fuéramos otra persona.

**Qué agregamos.** `tests/test_processor.py` con 15 pruebas automáticas de
validación, persistencia, reintento y errores. También guardamos las primeras
evidencias: versión del entorno, una respuesta real del Webhook, la corrida sin
reenvío y la salida de las pruebas.

**Qué decidimos.** Versionar `config_prueba.json` porque solo apunta al mock y no
tiene claves; versionar los estados de evidencia, pero no `data/state.json` ni
`config.json`; y publicar `workflow.json` sin credenciales embebidas, para que la
credencial se elija al importar y no se filtre la clave.

**Qué nos costó.** El repositorio remoto existía pero estaba vacío, y la carpeta
local todavía no era un repositorio git. Además, la evidencia de la línea de base
tenía 13 entradas porque se copió después de probar `consulta_013`; la corregimos
a las 12 del starter.

**Cómo lo verificamos.** Corrimos el clon real, comparamos los conteos (12
resueltas, luego 12 omitidas), revisamos los archivos versionados y buscamos
claves o rutas locales. Confirmamos que los enlaces del README apuntaran a
archivos existentes.

**IA.** DeepSeek y OpenCode ayudaron con la revisión de archivos, el chequeo de
secretos y el guion de la prueba desde el clon. Todo se verificó ejecutando el
clon, no solo leyendo el README.

### 2/12 — Automatizar la instalación con `preparar.py`

Para probar el sistema había que importar el workflow a mano, crear la credencial
y copiar la configuración. Nos pareció demasiada fricción para la defensa y para
que cada integrante lo probara en su PC, así que escribimos `preparar.py`.

**Qué hace.** Comprueba Docker, levanta n8n con `docker compose up -d --wait`,
crea `config.json`, pide la clave de Gemini sin mostrarla, la importa cifrada como
credencial, importa y activa `workflow.json`, y espera a que la URL de producción
responda. La primera vez se detiene para que se cree la cuenta local de n8n; en
la segunda ejecución termina todo. Con `--probar` manda una consulta real.

**Qué decidimos.** La clave nunca se escribe en el repositorio ni en un archivo
versionado: se pasa al contenedor, se importa y el temporal se borra. El script
es idempotente: si el workflow ya existe lo actualiza y, si se ejecuta sin clave,
conserva la credencial que ya tenía.

**Qué nos costó.** Después de activar el workflow, n8n tarda unos segundos en
registrar la URL de producción y la primera consulta recibía 404. Agregamos una
espera que consulta el Webhook hasta que responde como activo. También
descubrimos que una segunda ejecución sin clave reimportaba el workflow sin
credencial y la perdía; lo corregimos conservando el workflow existente.

**Cómo lo verificamos.** Hicimos un clon limpio en una carpeta temporal y un
proyecto Docker aparte (`ch-alta`, puerto 5682) para no tocar el entorno real.
Primera ejecución: se detuvo pidiendo la cuenta. Segunda, con clave: credencial,
workflow activo y consulta real resuelta. Tercera, con `--sin-clave`: el bot
siguió respondiendo. La salida completa quedó en
`docs/evidencias/alta_automatica.txt`.

**IA.** DeepSeek y OpenCode generaron el script y los textos. Se probaron
ejecutando el flujo completo en el clon aislado, no leyendo el código.

### 3/12 — Revisión cruzada y cierre técnico

Nos juntamos con una lista corta: revisar entre los tres lo que un lector externo
iba a ver. No fue “cada uno lo suyo”: los tres habíamos tocado el repositorio, el
workflow y las pruebas durante la semana, así que nos repartimos los frentes solo
para no duplicar la lectura y después comparamos lo que había encontrado cada uno.

**Repositorio y documentación.** Confirmamos los conteos que se repiten en la
documentación: 12 consultas del starter, 15 casos propios, 27 en el estado, 23
pruebas y 8+4 / 8+7 en los resultados. Verificamos que no hubiera `config.json`,
`data/state.json` ni claves versionadas, y que los enlaces apuntaran a archivos
existentes. Lo que quedó flojo fue la evidencia visual: faltan capturas de la
terminal, del workflow activo y del nodo Gemini sin la clave a la vista.

**n8n, prompt y contenido.** Revisamos el prompt contra la política: las siete
categorías, las cinco fuentes válidas y el detalle de que `horarios` es categoría
pero no fuente. Confirmamos que la `005` se resuelve y la `021` se deriva con el
prompt v5, y que las respuestas derivadas explican el motivo. Repasamos los 15
casos propios y no encontramos regresiones nuevas.

**Cierre técnico.** Hicimos la auditoría final del repositorio y de la instalación.
Encontramos que `preparar.py --probar` enviaba la consulta de prueba con `urllib`
en lugar de `call_n8n`, así que lo cambiamos para que haya un solo transporte
hacia el Webhook, igual que en el bot y el procesador. Comprobamos que el
contenedor levantara después de un reinicio y que `preparar.py --sin-clave`
conservara la credencial. Las 23 pruebas siguieron pasando. El cambio quedó en el
commit `e36fa3f`, publicado en `main`.

**IA.** DeepSeek y OpenCode ayudaron a recorrer el repositorio, comparar conteos
y detectar enlaces o referencias inconsistentes. La decisión de qué corregir y
qué dejar pendiente fue del equipo.

### 4/12 — Volver a probar el sistema completo

Reabrimos el entorno y repetimos las pruebas principales para confirmar que todo
siguiera funcionando después de los cambios:

- n8n levantó `healthy` con `docker compose up -d --wait`.
- Una consulta resuelta devolvió `resolved`, con el contrato de seis campos.
- Una consulta sin información devolvió `needs_review`, con `answer: null`,
  motivo y fuentes.
- `python processor.py` omitió las 12 consultas ya finalizadas, sin hacer
  solicitudes nuevas.
- `python bot.py --once ...` respondió con los tres cursos y `Fuentes: cursos`.
- Las 23 pruebas automáticas siguieron pasando.

### 5/12 — Revisar la documentación y preparar la entrega

Reescribimos esta bitácora para que el proceso se entendiera de punta a punta y
para dejar explícito el uso de DeepSeek y OpenCode, los motivos y los controles de
seguridad, ética y gobernanza. También simplificamos el README para que la
portada del repositorio no estuviera sobrecargada y el detalle quedara en `docs/`.

**Lo que queda.** La revisión y firma del equipo, las capturas de n8n, los
ensayos, el video de respaldo y el tag `v1.0`. En la sección 6 está qué pide la
consigna y qué es una recomendación nuestra.

### 6/12 — Prueba en la PC de Abigail

Abigail repitió el alta en su PC, con un clon del repositorio
(`abigailrey@0192 Proyecto-final-`). Compartió la captura en Discord y después
la transcribimos en
`docs/evidencias/prueba_pc_abigail_2026-12-06.txt`.

**Alta.** `preparar.py` actualizó el workflow existente, lo activó y la consulta
real respondió: “El curso de Programación Inicial dura ocho semanas.”

**Bot.** Una consulta resuelta devolvió los tres cursos con duración y
`Fuentes: cursos`. Una consulta sobre becas se derivó con motivo y fuentes.
También probó qué pasaba si escribía comandos técnicos en el bot
(`python3 -m unittest...` y `python3 processor.py`): los derivó como fuera de
alcance, con fuente `institucion`, sin inventar una respuesta.

**Pruebas y procesador.** Las 23 pruebas pasaron en 0.011 s. La corrida de
`processor.py` sobre el inbox muestra 001–006 y 008 `resolved`, y la `007` quedó
en `error` con “El Webhook devolvió HTTP 500” (intento 1). El procesador siguió
con las demás y no la marcó `needs_review`: es el comportamiento esperado ante un
fallo técnico, y queda reintentable.

**Qué confirmó.** Que el alta funciona en otra PC, que el bot distingue una
consulta resuelta, una derivada y una consulta fuera de alcance, y que el camino
de error no se confunde con una derivación. La captura se corta en la 008, así
que no se transcribieron las consultas 009–012.

**Coordinación.** Abigail compartió las instrucciones de prueba y las capturas en
Discord; Alejo dijo que sumaría esos resultados a la bitácora. Eso es lo que
hacemos en esta entrada. Para armar la guía corta de pruebas en las PCs, Abigail
se apoyó en instrucciones generadas con ChatGPT; las ejecutó y las verificó en su
equipo.

### 10/12 — Confirmación en las tres PC y cierre

El equipo confirmó que el alta y el uso funcionan en las tres PC. Abigail había
dejado su captura el 6/12 y el mismo procedimiento de `docs/guia-uso.md` funcionó
en las otras dos. En `docs/evidencias/` queda transcrita solo la captura de
Abigail; si se quiere respaldo visual de las otras dos, falta adjuntarlo. Eso es
un control interno, no un requisito de la consigna.

**Verificación.** Volvimos a correr las 23 pruebas automáticas: OK. El
repositorio sigue sin claves ni estados versionados.

**Qué falta para la entrega.** Ensayar la demo con los tres integrantes y que
cada uno pueda explicar cualquier artefacto. Después, los controles internos:
revisión y firmas, capturas de n8n, video de respaldo y tag `v1.0` del 14/12.
La entrega es el 15/12.

### 13/12 — Diapositivas y verificación contra la consigna

Armamos `presentacion/diapositivas.html`: seis pantallas que siguen el guion
(título, problema y alcance, arquitectura, demo, pruebas y mejora, cierre). Se
abre en el navegador con doble clic, sin internet ni dependencias, con
navegación por teclado y salida a PDF desde el diálogo de impresión.

También volvimos a contrastar todo el proyecto con la consigna y con la rúbrica
v0.3.0 del starter: los hitos, el contrato, las pruebas, la comparación de la
mejora y la documentación están. Lo único con puntos en juego sigue siendo el
ensayo de la demo y la comprensión compartida.

**Verificación.** 23 pruebas OK, repositorio público en `main` y sin claves ni
estados versionados.

**Lo que queda.** El ensayo con los tres, la última pasada desde un clon limpio
y los controles internos: firmas, capturas, video y tag `v1.0` del 14/12.

### 13/12 — Reunión final: todo listo

Nos volvimos a reunir los tres y cerramos el trabajo del integrador.

- **Dejamos todo listo**: repositorio, documentación, pruebas, evidencias y
  presentación.
- **Probamos en cada PC** que el alta y el uso funcionaran, con el mismo
  procedimiento de la guía.
- **Armamos la presentación** y recorrimos juntos cada paso, para que cualquiera
  pueda explicarlo en la defensa.
- **Decisión del equipo**: no se hacen más pruebas ni cambios. Lo que queda es
  congelar el repositorio el 14/12 (tag `v1.0`) y entregar el 15/12.

Las diapositivas quedaron también en PDF: `presentacion/diapositivas.pdf`,
6 páginas en A4 horizontal.

### 14/12 — Limpieza final y congelamiento

Sacamos del repositorio lo que ya no aportaba a la entrega: la carpeta
`plantillas/` del starter y el checklist interno `docs/revision-equipo.md`, que
había quedado sin firmar y no es un requisito de la consigna. Los documentos
oficiales del starter (`especificacion_tecnica.md`, `guia_de_inicio.md` y
`criterios_evaluacion.md`) se conservan porque definen el contrato y la rúbrica.

**Verificación final.** 23 pruebas OK, enlaces internos OK, sin claves ni
estados versionados y sin archivos de relleno.

**Cierre.** El repositorio queda congelado con el tag `v1.0`. No se suben más
cambios: la entrega es el 15/12.

## 5. Estado al 14/12

| Artefacto | Estado |
|---|---|
| `processor.py`, `bot.py`, `preparar.py` | Completos; 23 pruebas automáticas OK |
| Workflow de n8n | 7 nodos, prompt v5 embebido, activo en `/webhook/consultas` |
| Integración real (2/12) | 27 consultas: 16 `resolved`, 11 `needs_review`, 0 errores |
| Prueba en las PC | Confirmada en las tres; captura transcrita solo de Abigail |
| Repositorio | Público, `main` al día, sin claves ni estados |
| Documentación | README, diseño, pruebas, guía de uso, presentación y evidencias |
| Diapositivas | `presentacion/diapositivas.html` y `diapositivas.pdf`, 6 pantallas |
| Bitácora | 9 jornadas, decisiones, errores, verificaciones y uso de IA |
| Revisión del equipo | Hecha en la reunión final del 13/12 |
| Demo y presentación | Recorrido de cada paso en la reunión final; sin más pruebas ni cambios |
| Cierre | Repositorio congelado con tag `v1.0`; entrega el 15/12 |

## 6. Qué pide la consigna y qué es recomendación nuestra

La consigna y la rúbrica piden una solución funcional, una bitácora, pruebas con
evidencias, una comparación de mejora, una demostración y comprensión compartida.
No piden capturas, video, tag ni firmas: eso es parte de nuestro control interno.

| Ítem | ¿Lo pide la consigna? | Para qué sirve | Estado |
|---|---|---|---|
| Repositorio público con README | Sí (entrega) | Mostrar y reproducir la solución | Hecho |
| Bitácora del proceso | Sí (45 pts) | Proceso, decisiones, evolución y IA | Hecho, a revisión |
| Pruebas y evidencias | Sí (15 pts) | Casos, resultados y comparación | Hecho (texto y JSON) |
| Entorno reproducible | Sí (6 pts) | Que otra persona pueda ejecutarlo | Hecho (clon limpio y tres PC) |
| Demostración y defensa | Sí (20 pts) | Mostrar el recorrido y responder | Hecho: recorrido de cada paso en la reunión del 13/12 |
| Comprensión compartida | Sí (10 pts) | Que todos expliquen cualquier artefacto | Hecho: recorrido conjunto de la presentación |
| Capturas de terminal y n8n | No explícito | Evidencia visual complementaria | Parcial: capturas de Abigail transcritas; faltan n8n y las otras dos |
| Probar el alta en cada PC | No explícito | Refuerza la reproducibilidad | Hecho en las tres PC |
| Modelo disponible con cada clave | Guía de inicio | Verificación del entorno | Verificado en las tres PC |
| Diapositivas | No explícito | Apoyo visual de la exposición | Hecho: 6 pantallas en HTML y PDF |
| Video de respaldo | No | Plan B si falla la demo | Cerrado el 13/12: no se harán más pruebas ni cambios |
| Tag `v1.0` | No | Control interno de la entrega | Hecho el 14/12 |

## 7. Declaración de uso de IA

El código y la documentación se desarrollaron con **DeepSeek y OpenCode** por su
capacidad y facilidad para iterar, escribir y revisar. La IA no reemplazó el
criterio del equipo: propuso, redactó y ejecutó tareas, mientras el equipo
decidió, probó y verificó. Se cuidaron la seguridad (sin secretos ni datos
reales), la ética (sin inventar, derivando a humano cuando corresponde) y la
gobernanza (decisiones registradas, revisión cruzada y responsabilidad
compartida). Esta bitácora fue reescrita con IA para que el resultado fuera
profesional, legible y claro; el contenido factual se contrastó con el repositorio
y las evidencias.
