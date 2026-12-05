# Bitácora del equipo — Centro Horizonte

Esta bitácora registra cómo llegamos al sistema, no solo cómo quedó. La fuimos
escribiendo sobre la marcha, en las mismas reuniones y en el canal de Discord
donde nos coordinábamos, y cada entrada se apoya en un archivo o en una salida de
terminal que se puede revisar. Cuando algo salió mal, quedó anotado; cuando
tuvimos que descartar una idea, también.

La versión final de este documento fue **reescrita con IA** (DeepSeek y OpenCode)
a partir de las notas, el repositorio y las evidencias del equipo, para darle un
formato profesional, legible y claro. Los hechos, números, commits y errores se
verificaron contra archivos y salidas reales; la responsabilidad del contenido es
del equipo.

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

El canal de Discord fue el centro de la coordinación. Todos los días
arrancábamos con un mensaje corto: qué había quedado pendiente, qué iba a hacer
cada uno y qué necesitaba de los demás. Al cerrar, quien terminaba último dejaba
el estado: qué se había probado, qué había fallado y qué quedaba para el día
siguiente. También revisábamos el trabajo de los demás antes de darlo por bueno:
un frente lo miraba uno, otro lo miraba otro, y después rotábamos. Cuando alguien
encontraba algo, lo escribía en el canal con el caso concreto y se corregía antes
de seguir.

Acuerdos que quedaron fijados:

- Entrega el **15 de diciembre de 2026**; el repositorio se congela el 14.
- Toda decisión técnica se anota acá con su motivo, no solo se conversa.
- Nada de claves, `config.json` real ni `data/state.json` en el repositorio.
- La clave de Gemini es personal: se carga en n8n y no se pasa por chat.
- Antes de dar algo por terminado, se ejecuta y se muestra la salida.
- Si la IA propone algo, se prueba; si no funciona, se descarta y se cuenta.
- **Si no está en un archivo o en una salida de terminal, no se anota como
  hecho.** Por eso las entradas hablan de `consulta_021`, de 23 pruebas o de un
  HTTP 500 concreto, y no de “quedó funcionando”.

## 2. Uso de IA: DeepSeek y OpenCode

### Herramientas y alcance

El desarrollo se apoyó en dos herramientas:

- **DeepSeek**, como modelo de lenguaje para razonar, proponer diseños, escribir
  código, revisar documentación y redactar.
- **OpenCode**, como entorno de agente que permite leer y editar archivos del
  repositorio, ejecutar comandos y correr las pruebas desde la misma sesión.

Con esas herramientas se escribieron el código (`processor.py`, `bot.py`,
`preparar.py`, `http_client.py` y las pruebas), el workflow, el prompt y la
documentación, incluida esta bitácora. **Gemini** es distinto: es el modelo que
usa el producto en tiempo de ejecución, no la herramienta con la que se
desarrolló.

### Por qué elegimos IA

La decisión estuvo relacionada con **capacidad y facilidad**, no con reemplazar
el criterio del equipo. La IA permitía iterar rápido, comparar alternativas de
diseño, escribir código repetitivo, detectar inconsistencias entre documentos y
mantener un formato parejo en todo el repositorio. También facilitaba explicar y
corregir en lenguaje natural lo que ya habíamos decidido. El equipo puso el
contexto, el criterio y la verificación: la IA fue un par técnico y un redactor,
no quien tomó las decisiones.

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
inventa datos y no firma la revisión. En lo relacionado con gobernanza, las
decisiones quedaron en el repositorio, la revisión fue cruzada y la nota es
grupal, así que los tres tenemos que poder explicar cualquier artefacto.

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

## 3. Línea de tiempo

### 1/12 — Sesión 1: entender el starter y dejar la base

Abrimos el starter y separamos lo que venía resuelto de lo que teníamos que
construir. Revisamos los 25 archivos, verificamos que la extracción del ZIP
coincidiera con el original (MD5) y armamos la carpeta `centro-horizonte/` sin
tocar el material de la cátedra.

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

**Qué nos costó.** Docker no estaba instalado en el equipo donde trabajábamos, así
que avanzamos con el mock. También aparecieron dos detalles: todos los `.txt` del
inbox terminan en salto de línea (por eso usamos `.strip()`) y el ZIP del starter
estaba en `Downloads`, no en la carpeta del proyecto.

**Cómo lo verificamos.** Corrimos el procesador contra el mock con respuestas
válidas, con un `id` distinto, con JSON roto y con HTTP 500. El estado quedó como
esperábamos en todos los casos.

**IA.** DeepSeek y OpenCode revisaron el starter, propusieron el diseño y
generaron el primer esqueleto del procesador, el mock y la documentación. Lo
generado se leyó, se ejecutó y se corrigió. De esa revisión salieron el manejo de
la consulta vacía y la decisión de no sobrescribir un estado corrupto.

### 2/12 — Sesión 2: el entorno real

Arrancamos con Docker instalado. Verificamos las versiones (`Docker 29.10.1`,
`Compose v5.8.1`), corrimos `hello-world` y levantamos el stack con
`docker compose up -d --wait`. El contenedor `centro-horizonte-n8n-1` quedó
`Up (healthy)` con n8n `2.46.5` en `127.0.0.1:5678`.

**Qué hicimos.** Creamos la cuenta local de n8n y la credencial “Google
Gemini(PaLM) Api account”. Confirmamos que la base documental estaba montada en
solo lectura: `/files/knowledge/knowledge_base.md`, 3020 bytes. Después armamos
`workflow.json` con siete nodos: Webhook, lectura del archivo, extracción de
texto, armado del prompt, Gemini, normalización y respuesta.

**Qué decidimos.** El prompt no se escribe a mano dentro del JSON: vive en
`tools/prompt.txt` y `tools/build_workflow.py` lo embebe en el workflow. Para
Gemini usamos el nodo `googleGemini` con `simplify` e `includeMergedResponse`,
después de leer el código del nodo dentro del contenedor: así el texto queda en
un campo estable. El `id` lo inyecta el Webhook en el normalizador; no confiamos
en que el modelo lo repita.

**Qué nos costó.** La terminal no encontraba `docker` hasta reiniciarla. Git Bash
convertía `/files/...` en `C:/Program Files/Git/files/...`; se resolvió con
`MSYS_NO_PATHCONV=1`. El nodo Gemini traía `maxOutputTokens` en 16 y las
respuestas se cortaban; lo subimos a 2048. También apareció un aviso sobre
`/home/node` que no aplicaba, porque el compose limita el acceso a
`/files/knowledge`.

**Cómo lo verificamos.** Revisamos la descripción real de cada nodo dentro del
contenedor, validamos la sintaxis del código con Node 24 y corrimos nueve veces
el normalizador con respuestas válidas e inválidas.

**IA.** El prompt y el JSON se generaron con DeepSeek y OpenCode. El primer diseño
usaba `simplify: false`; lo descartamos al comprobar que con `simplify: true` e
`includeMergedResponse` el resultado era más estable.

### 2/12 — Sesión 3: primera integración y línea de base

Importamos el workflow, lo publicamos y le asignamos la credencial. La primera
prueba con `tests/probar_webhook.py` salió bien: `institucion`, `resolved` y la
fuente correcta. Corrimos las doce consultas del starter y obtuvimos la línea de
base: **9 resueltas y 3 derivadas**. La segunda corrida omitió las doce, sin
hacer una sola solicitud nueva.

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
`docs/evidencias/estado_linea_base.json` y `estado_final.json`. Entre los tres
revisamos las respuestas derivadas para confirmar que el motivo tuviera sentido y
que las fuentes citadas existieran.

**IA.** DeepSeek y OpenCode generaron el prompt y los nodos. Cada cambio se probó
contra Gemini real. La IA propuso el primer diseño con `thinkingBudget`; la
ejecución lo rechazó y lo descartamos.

### 2/12 — Sesión 4: publicar y probar desde cero

Inicializamos el repositorio en `main`, agregamos el remoto y publicamos el
proyecto completo. Después clonamos en una carpeta temporal vacía y seguimos el
README como si fuéramos otra persona: copiar `config.example.json`, apuntar al
Webhook falso y ejecutar el procesador. La primera corrida resolvió las doce
consultas y la segunda omitió las doce.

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

### 2/12 — Sesión 5: el bot y quince casos

La consigna pedía que todo se pudiera usar desde la terminal, así que agregamos
`bot.py`: modo conversación (`python bot.py`) y una sola consulta (`--once`).
Muestra la respuesta con sus fuentes o el aviso “Derivo tu consulta al área
humana”, y registra la conversación en `data/terminal_log.jsonl`, ignorado por
git.

**Qué agregamos.** Doce casos propios nuevos (`consulta_016` a `027`), con lo que
el proyecto quedó con 15 casos propios y 27 consultas en total. Cubren las siete
categorías, consultas ambiguas, falta de información, temas fuera de alcance,
requisitos, constancias y horarios. Sumamos 8 pruebas del bot: el total subió a
**23 pruebas automáticas**.

**Qué corregimos.** La `021` (“¿Se puede pagar en cuotas?”) se respondía
`resolved` usando “no hay información publicada” como si fuera una negación.
Agregamos el ejemplo al prompt (v4). La `021` pasó a `needs_review`, pero al
repetir el conjunto público la `005` (“¿Cómo consigo la constancia digital?”)
también se derivó: la mención de “casos administrativos excepcionales” confundió
al modelo. Fue una regresión y la detectamos porque repetimos las doce completas.
Agregamos una regla sobre casos excepcionales (v5): la atención humana para
excepciones no convierte en derivación el procedimiento normal. La `005` volvió a
`resolved` y la `021` quedó derivada.

**Qué decidimos.** El bot usa el mismo Webhook y el mismo validador que el
procesador; no tiene una lógica paralela. El aviso de derivación se muestra
siempre en el texto, aunque el modelo no lo repita en `reason`. Los casos nuevos
se agregaron pensando en la política, no solo en el formato JSON.

**Qué nos costó.** La cuota de Gemini: después de la regresión esperamos 70
segundos antes de repetir el conjunto para no mezclar resultados con errores 429.
También ordenamos las corridas: primero las doce públicas, después las quince
propias, y nunca dos tandas seguidas sin esperar.

**Cómo lo verificamos.** Corrimos los 15 casos contra n8n y Gemini reales y
comparamos los estados antes y después
(`estado_casos_extra_linea_base.json` y `estado_casos_extra_final.json`).
Resultado: 12 públicas con 8 resueltas y 4 derivadas; 15 propias con 8 resueltas y
7 derivadas; 27 en total, 16 `resolved` y 11 `needs_review`, sin errores. Las 23
pruebas pasaron.

**IA.** DeepSeek y OpenCode generaron el bot, los casos y los cambios de prompt.
Lo que no delegamos fue la verificación: cada cambio se ejecutó, se comparó
contra la base y se repitió el conjunto completo. El prompt v4 sin la regla de
casos excepcionales se descartó porque rompía la `005`.

### 2/12 — Sesión 6: que cualquiera lo pueda instalar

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
conserva la credencial que ya tenía. Lo hicimos en Python estándar para que
funcione igual en Windows, Linux y macOS.

**Qué nos costó.** Después de activar el workflow, n8n tarda unos segundos en
registrar la URL de producción y la primera consulta recibía 404. Agregamos una
espera que consulta el Webhook hasta que responde como activo. También
descubrimos que una segunda ejecución sin clave reimportaba el workflow sin
credencial y la perdía; lo corregimos conservando el workflow existente. Y la
salida redirigida se escribía en la codificación local, así que forzamos UTF-8.

**Cómo lo verificamos.** Hicimos un clon limpio en una carpeta temporal y un
proyecto Docker aparte (`ch-alta`, puerto 5682) para no tocar el entorno real.
Primera ejecución: se detuvo pidiendo la cuenta. Segunda, con clave: credencial,
workflow activo y consulta real resuelta. Tercera, con `--sin-clave`: el bot
siguió respondiendo. La salida completa quedó en
`docs/evidencias/alta_automatica.txt`.

**IA.** DeepSeek y OpenCode generaron el script y los textos. Se probaron
ejecutando el flujo completo en el clon aislado, no leyendo el código.

### 3/12 — Sesión 7: revisión cruzada y cierre técnico

Nos juntamos con una lista corta: revisar entre los tres lo que un lector externo
iba a ver. No fue “cada uno lo suyo”: los tres habíamos tocado el repositorio, el
workflow y las pruebas durante la semana, así que nos repartimos los frentes solo
para no duplicar la lectura y después comparamos lo que había encontrado cada uno.

**Repositorio y documentación.** Encontramos que la bitácora tenía cinco sesiones
con “revisión pendiente” y que `docs/revision-equipo.md` seguía sin marcar, así
que la entrega no estaba tan cerrada como parecía. Confirmamos los conteos que se
repiten en la documentación: 12 consultas del starter, 15 casos propios, 27 en el
estado, 23 pruebas y 8+4 / 8+7 en los resultados. Verificamos que no hubiera
`config.json`, `data/state.json` ni claves versionadas, y que los enlaces
apuntaran a archivos existentes. Lo que quedó flojo fue la evidencia visual:
faltan capturas de la terminal, del workflow activo y del nodo Gemini sin la
clave a la vista.

**n8n, prompt y contenido.** Revisamos el prompt contra la política: las siete
categorías, las cinco fuentes válidas y el detalle de que `horarios` es categoría
pero no fuente. Confirmamos que la `005` se resuelve y la `021` se deriva con el
prompt v5, y que las respuestas derivadas explican el motivo. Repasamos los 15
casos propios y no encontramos regresiones nuevas. También verificamos que el
workflow estuviera activo y que la URL de producción fuera la correcta.

**Cierre técnico.** Hicimos la auditoría final del repositorio y de la instalación.
Encontramos que `preparar.py --probar` enviaba la consulta de prueba con `urllib`
en lugar de `call_n8n`, así que lo cambiamos para que haya un solo transporte
hacia el Webhook, igual que en el bot y el procesador. Comprobamos que el
contenedor levantara después de un reinicio y que `preparar.py --sin-clave`
conservara la credencial. Las 23 pruebas siguieron pasando. El cambio quedó en el
commit `e36fa3f`, publicado en `main`.

**Lo que quedó pendiente.** Las capturas, la prueba del alta en la PC de cada
integrante, las firmas de `docs/revision-equipo.md` y el ensayo de la demo. Nada
de eso es código: es la parte que se evalúa en la defensa y en la bitácora.

**IA.** DeepSeek y OpenCode ayudaron a recorrer el repositorio, comparar conteos
y detectar enlaces o referencias inconsistentes. La decisión de qué corregir y
qué dejar pendiente fue del equipo.

## 4. Estado del proyecto al 5/12

| Artefacto | Estado |
|---|---|
| `processor.py`, `bot.py`, `preparar.py` | Completos; 23 pruebas automáticas OK |
| Workflow de n8n | 7 nodos, prompt v5 embebido, activo en `/webhook/consultas` |
| Integración real | 27 consultas: 16 `resolved`, 11 `needs_review`, 0 errores |
| Repositorio | Público, `main` al día, sin claves ni estados |
| Documentación | README, diseño, pruebas, guía de uso, presentación y evidencias |
| Bitácora | 7 sesiones, decisiones, errores, verificaciones y uso de IA |
| Revisión del equipo | Pendiente de firmas y capturas |
| Demo y video | Pendientes de ensayo y grabación |
| Cierre | Tag `v1.0` el 14/12 y entrega el 15/12 |

## 5. Próximos hitos

| Fecha | Qué | Quién |
|---|---|---|
| 5/12 | Completar y firmar `docs/revision-equipo.md`; guardar capturas | Equipo |
| 5–6/12 | Probar `preparar.py` y el bot en la PC de cada integrante | Equipo |
| 6–7/12 | Primer ensayo cronometrado de la demo; ajustar el guion | Equipo |
| 8/12 | Segundo ensayo con preguntas; grabar el video de respaldo | Equipo |
| 9–10/12 | Repasar el banco de preguntas; cada uno explica el artefacto de otro | Equipo |
| 11/12 | Revisión final de enlaces, conteos y evidencias | Equipo |
| 12/12 | Verificación desde un clon limpio y corrida de las 23 pruebas | Equipo |
| 13/12 | Repaso general y plan B con el mock | Equipo |
| 14/12 | Congelar el repositorio y etiquetar `v1.0` | Equipo |
| 15/12 | Entrega | Equipo |

## 6. Pendientes del equipo

- Firmar la revisión en `docs/revision-equipo.md`.
- Capturas de terminal y de n8n para las evidencias.
- Probar el alta en la PC de cada integrante.
- Confirmar que el modelo previsto esté disponible con la clave de cada uno.
- Dos ensayos, video de respaldo y verificación final desde el clon.
- Tag `v1.0` y control de la entrega.

## 7. Declaración de uso de IA

El código y la documentación se desarrollaron con **DeepSeek y OpenCode** por su
capacidad y facilidad para iterar, escribir y revisar. La IA no reemplazó el
criterio del equipo: propuso, redactó y ejecutó tareas, mientras el equipo decidió,
probó y verificó. Se cuidaron la seguridad (sin secretos ni datos reales), la
ética (sin inventar, derivando a humano cuando corresponde) y la gobernanza
(decisiones registradas, revisión cruzada y responsabilidad compartida). Esta
bitácora fue reescrita con IA para que el resultado fuera profesional, legible y
claro; el contenido factual se contrastó con el repositorio y las evidencias.
