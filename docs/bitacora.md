# Bitácora del equipo — Centro Horizonte

Esta bitácora registra cómo llegamos al sistema, no solo cómo quedó. La fuimos
escribiendo sobre la marcha, en las mismas reuniones y en el mismo canal de
Discord donde nos coordinábamos, y cada entrada se apoya en un archivo o en una
salida de terminal que se puede revisar. Cuando algo salió mal, quedó anotado;
cuando tuvimos que descartar una idea, también.

Las fechas son las de la reunión de trabajo. El proyecto se hizo en pocos días y
con bastante intensidad, así que hay jornadas con más de una sesión: preferimos
separarlas por tema antes que mezclar en un mismo párrafo el entorno, el prompt y
la publicación del repositorio.

## El equipo y los acuerdos

| Integrante | Rol | Qué tomó cada una |
|---|---|---|
| Abigail Rey | Coordinación y documentación | Repositorio, bitácora, README, presentación, control de entregables y revisión de que no se filtraran datos locales |
| Alejo Fernández | Python y entorno | `processor.py`, `bot.py`, `preparar.py`, validación del contrato, persistencia, Docker y credencial de Gemini |
| Estela Barreto | n8n y prompt | Workflow, lectura de la base documental, prompt, pruebas de contenido y revisión de las respuestas contra la política |

Los roles fueron la propuesta inicial y se mantuvieron, pero la regla desde el
primer día fue que ninguna explicara solo “su” parte. La nota es una sola para el
equipo y en la defensa pueden preguntar a cualquiera, así que cada una tuvo que
entender también el trabajo de las demás.

Acuerdos que quedaron fijados en el canal:

- Entrega el **15 de diciembre de 2026**; el repositorio se congela el 14.
- Toda decisión técnica se anota acá con su motivo, no solo se conversa.
- Nada de claves, `config.json` real ni `data/state.json` en el repositorio.
- La clave de Gemini es personal: se carga en n8n y no se pasa por chat.
- Antes de dar algo por terminado, se ejecuta y se muestra la salida.
- Si la IA propone algo, se prueba; si no funciona, se descarta y se cuenta.

## Cómo trabajamos

El canal de Discord fue el centro de la coordinación. Todos los días arrancábamos
con un mensaje corto: qué había quedado pendiente de la jornada anterior, qué iba
a hacer cada una y qué necesitaba de las otras. Al cerrar, la última que terminaba
dejaba el estado: qué se había probado, qué había fallado y qué quedaba para el
día siguiente. Esa rutina de check-in y check-out es la que después volcábamos
acá, con los números y los archivos que la respaldan.

También nos acostumbramos a revisar el trabajo de la otra antes de darlo por
bueno. No era una firma protocolar: Abigail miraba que el repositorio no tuviera
rutas locales ni claves y que los números de la documentación coincidieran con
las evidencias; Estela revisaba el prompt y las respuestas contra la base
documental; Alejo revisaba que lo que se documentaba se pudiera ejecutar desde
cero. Cuando alguna encontraba algo, lo escribía en el canal con el caso concreto
y se corregía antes de seguir.

Otra regla que nos ahorró discusiones: **si no está en un archivo o en una salida
de terminal, no se anota como hecho**. Por eso las entradas hablan de
`consulta_021`, de 23 pruebas o de un HTTP 500 concreto, y no de “quedó
funcionando”.

## Línea de tiempo

### 1/12 — Sesión 1: entender el starter y dejar la base

Nos juntamos después de leer la consigna. La primera parte de la reunión fue
abrir el starter y entender qué venía resuelto y qué teníamos que construir
nosotras. Revisamos los 25 archivos, verificamos que la extracción del ZIP
coincidiera con el original (MD5) y armamos la carpeta `centro-horizonte/` sin
tocar el material de la cátedra.

**Qué hicimos.** Esa misma tarde quedó el esqueleto de `processor.py`: lectura de
`config.json`, recorrido del inbox en orden, validación del contrato de seis
campos, escritura atómica del estado y manejo de los casos técnicos (consulta
vacía, estado corrupto, fallo del Webhook). Para poder probarlo sin depender de
Docker escribimos `tests/mock_webhook.py`, que simula respuestas válidas e
inválidas. También dejamos `docs/diseno.md` con el recorrido de datos y los
primeros tres casos propios en `inbox_extra/`: una consulta ambigua, una de
varias partes y una fuera de alcance.

**Qué decidimos.** Python no iba a clasificar ni redactar nada: eso quedaba del
lado de n8n y Gemini. La comunicación con el Webhook se haría solo con
`call_n8n`, la función que provee el starter, para no tener dos caminos distintos
hacia el mismo lugar. Descartamos desde el principio RAG, embeddings y que Python
llamara directo a Gemini: la consigna pide que el modelo esté integrado desde
n8n, y agregar una base vectorial no sumaba puntos.

**Qué nos costó.** Docker no estaba instalado en el equipo donde estábamos
trabajando. Lo confirmamos con `docker --version` y con la ausencia de
`C:\Program Files\Docker`, así que ese día avanzamos con el mock y dejamos el
workflow para cuando el entorno estuviera disponible. También aparecieron dos
detalles chicos: todos los `.txt` del inbox terminan en salto de línea (por eso
la consulta vacía se detecta con `.strip()`) y el ZIP del starter no estaba en la
carpeta del proyecto, sino en `Downloads`.

**Cómo lo verificamos.** Corrimos el procesador contra el mock con respuestas
válidas, con un `id` distinto, con JSON roto y con HTTP 500. En todos los casos
el estado quedó como esperábamos: `resolved`, `needs_review` o `error`, sin
sobrescribir nada raro.

**Uso de IA.** Usamos un asistente para revisar el starter, proponer el diseño y
generar el primer esqueleto del procesador, el mock y la documentación. Lo
generado no se aceptó de una: se leyó, se ejecutó y se corrigió. De esa revisión
salieron, por ejemplo, el manejo de la consulta vacía y la decisión de no
sobrescribir un estado corrupto.

**Para la próxima.** Instalar Docker, levantar n8n y conseguir la credencial de
Gemini.

### 2/12 — Sesión 2: el entorno real

Arrancamos temprano con Docker ya instalado. Verificamos las versiones
(`Docker 29.10.1`, `Compose v5.8.1`), corrimos `hello-world` y levantamos el
stack con `docker compose up -d --wait`. El contenedor
`centro-horizonte-n8n-1` quedó `Up (healthy)` con n8n `2.46.5` en
`127.0.0.1:5678`.

**Qué hicimos.** Creamos la cuenta local de n8n y la credencial “Google
Gemini(PaLM) Api account”. Confirmamos que la base documental estaba montada en
solo lectura dentro del contenedor: `/files/knowledge/knowledge_base.md`, 3020
bytes. Después armamos `workflow.json` con siete nodos: Webhook, lectura del
archivo, extracción de texto, armado del prompt, Gemini, normalización y
respuesta.

**Qué decidimos.** El prompt no se escribe a mano dentro del JSON: vive en
`tools/prompt.txt` y `tools/build_workflow.py` lo embebe en el workflow. Así se
puede revisar y cambiar sin tocar la estructura del nodo. Para Gemini elegimos el
nodo `googleGemini` v1.2 con `simplify` e `includeMergedResponse`, después de
leer el código del nodo dentro del contenedor: con esa combinación el texto del
modelo queda en un campo estable y no hay que parsear HTML ni adivinar formatos.
El `id` lo inyecta el Webhook en el normalizador; no confiamos en que el modelo
lo repita.

**Qué nos costó.** La terminal no encontraba `docker` hasta reiniciarla, así que
por un rato usamos la ruta completa del binario. Git Bash convertía `/files/...`
en `C:/Program Files/Git/files/...`; se resolvió con `MSYS_NO_PATHCONV=1`. El
nodo Gemini traía `maxOutputTokens` en 16 y las respuestas se cortaban; lo subimos
a 2048. También apareció un aviso del nodo de archivos sobre `/home/node`, que no
aplicaba porque el compose limita el acceso a `/files/knowledge`.

**Cómo lo verificamos.** Revisamos la descripción real de cada nodo dentro del
contenedor, validamos la sintaxis del código de los nodos con Node 24 y corrimos
nueve veces el normalizador con respuestas válidas e inválidas. La prueba contra
Gemini quedó para la sesión siguiente, cuando el workflow estuviera importado.

**Uso de IA.** El prompt y el JSON se generaron con asistencia. El primer diseño
usaba `simplify: false`; lo descartamos al comprobar que con `simplify: true` e
`includeMergedResponse` el resultado era más estable.

**Para la próxima.** Importar el workflow, asignar la credencial y hacer la
primera consulta real.

### 2/12 — Sesión 3: primera integración y línea de base

Importamos el workflow, lo publicamos y le asignamos la credencial. La primera
prueba con `tests/probar_webhook.py` salió bien: `institucion`, `resolved` y la
fuente correcta. A partir de ahí corrimos las doce consultas del starter y
obtuvimos la línea de base: **9 resueltas y 3 derivadas**. La segunda corrida
omitió las doce, sin hacer una sola solicitud nueva, y una consulta agregada
después (`consulta_013`) se procesó sola.

**Qué corregimos.** La línea de base no coincidía con lo que esperábamos: había
consultas que debían derivarse y se respondían como resueltas. La `011` (“¿Habrá
cursos presenciales en enero de 2027?”) usaba “no se publica información” como si
fuera una negación. Agregamos al prompt la distinción entre negación explícita y
falta de información. Después apareció la `015`, que pedía servicios bancarios y
migratorios: la institución no los presta, así que agregamos la regla de
`fuera_de_alcance`. Con las dos mejoras el conjunto quedó en **8 resueltas y 4
derivadas**, que era lo esperado antes de ejecutar.

**Qué nos costó.** Tres fallas técnicas reales. La primera, un HTTP 500 con
“Request contains an invalid argument”: el nodo enviaba `thinkingBudget: 0` y el
modelo no lo admite; lo quitamos. La segunda, respuestas sin `id` y con la
pregunta vacía: en esta versión de n8n el cuerpo llega como texto al nodo Code,
así que agregamos un `JSON.parse` defensivo y un respaldo con el `id` del
Webhook. La tercera, un `429 RESOURCE_EXHAUSTED`: la capa gratuita permite 15
solicitudes por minuto; esperamos 65 segundos y el reintento resolvió la consulta
que había quedado en `error`.

**Qué decidimos.** Un fallo de Gemini o de n8n no es una derivación: la ejecución
termina en error y Python lo guarda como `error`, con `attempts` y el detalle. Si
lo hubiéramos mandado a `needs_review`, habríamos escondido un problema técnico
detrás de una decisión de negocio. También decidimos repetir **todo** el conjunto
cada vez que tocábamos el prompt, no solo el caso que estábamos mirando.

**Cómo lo verificamos.** Comparamos cada respuesta con `knowledge_base.md`, una
por una, y guardamos los estados antes y después en
`docs/evidencias/estado_linea_base.json` y `estado_final.json`. Las tres
revisamos las respuestas derivadas para confirmar que el motivo tuviera sentido y
que las fuentes citadas existieran.

**Uso de IA.** El prompt y los nodos se generaron con asistencia. Cada cambio se
probó contra Gemini real y se comparó con el resultado esperado que habíamos
anotado antes de ejecutar. La IA propuso el primer diseño del nodo con
`thinkingBudget`; la ejecución lo rechazó y lo descartamos.

**Para la próxima.** Publicar el repositorio y comprobar que todo se pueda
reproducir desde una copia limpia.

### 2/12 — Sesión 4: publicar y probar desde cero

Inicializamos el repositorio en `main`, agregamos el remoto
`https://github.com/abigailrey/Proyecto-final-.git` y publicamos el proyecto
completo. Después clonamos en una carpeta temporal vacía y seguimos el README
como si fuéramos otra persona: copiar `config.example.json`, apuntar al Webhook
falso y ejecutar el procesador. La primera corrida resolvió las doce consultas y
la segunda omitió las doce.

**Qué agregamos.** `tests/test_processor.py` con 15 pruebas automáticas de
validación, persistencia, reintento y errores. También guardamos las primeras
evidencias en `docs/evidencias/`: versión del entorno, una respuesta real del
Webhook, la corrida sin reenvío y la salida de las pruebas.

**Qué decidimos.** Versionar `config_prueba.json` porque solo apunta al mock y no
tiene claves; versionar los estados de evidencia, pero no `data/state.json` ni
`config.json`; y publicar `workflow.json` sin credenciales embebidas, para que la
credencial se elija al importar y no se filtre la clave.

**Qué nos costó.** El repositorio remoto existía pero estaba vacío, y la carpeta
local todavía no era un repositorio git: hubo que inicializarlo y publicar la
rama. Además, la evidencia de la línea de base tenía 13 entradas porque se copió
después de probar `consulta_013`; la corregimos a las 12 del starter para que
coincidiera con la tabla del informe.

**Cómo lo verificamos.** Corrimos el clon real, comparamos los conteos (12
resueltas, luego 12 omitidas), revisamos la lista de archivos versionados y
buscamos claves o rutas locales. Abigail quedó a cargo de esa revisión y de que
los enlaces del README apuntaran a archivos que existieran.

**Uso de IA.** La revisión de archivos, el chequeo de secretos y el guion de la
prueba desde el clon se hicieron con asistencia. Todo se verificó ejecutando el
clon y no solo leyendo el README.

**Para la próxima.** Probar el bot por terminal y ampliar la cobertura de casos.

### 2/12 — Sesión 5: el bot y quince casos

La consigna pedía que todo se pudiera usar desde la terminal, así que agregamos
`bot.py`: modo conversación (`python bot.py`) y una sola consulta (`--once`).
Muestra la respuesta con sus fuentes o el aviso “Derivo tu consulta al área
humana”, y registra la conversación en `data/terminal_log.jsonl`, que está
ignorado por git.

**Qué agregamos.** Doce casos propios nuevos (`consulta_016` a `027`), con lo que
el proyecto quedó con 15 casos propios y 27 consultas en total. Cubren las siete
categorías, consultas ambiguas, falta de información, temas fuera de alcance,
requisitos, constancias y horarios. Sumamos 8 pruebas del bot: el total subió a
**23 pruebas automáticas**.

**Qué corregimos.** La `021` (“¿Se puede pagar en cuotas?”) se respondía
`resolved` usando “no hay información publicada” como si fuera una negación.
Agregamos el ejemplo al prompt (v4). La `021` pasó a `needs_review`, pero al
repetir el conjunto público la `005` (“¿Cómo consigo la constancia digital?”)
también se derivó: la mención de “casos administrativos excepcionales” en la
documentación confundió al modelo. Fue una regresión y la detectamos porque
repetimos las doce completas. Lo avisamos en el canal apenas lo vimos y paramos
hasta repetir el conjunto entero. Agregamos una regla sobre casos excepcionales
(v5): la atención humana para excepciones no convierte en derivación el
procedimiento normal. La `005` volvió a `resolved` y la `021` quedó derivada.

**Qué decidimos.** El bot usa el mismo Webhook y el mismo validador que el
procesador; no tiene una lógica paralela. El aviso de derivación se muestra
siempre en el texto, aunque el modelo no lo repita en `reason`. Y los casos
nuevos se agregaron pensando en la política, no solo en el formato JSON.

**Qué nos costó.** La cuota de Gemini: después de la regresión tuvimos que
esperar 70 segundos antes de repetir el conjunto para no mezclar resultados con
errores 429. También nos obligó a ordenar las corridas: primero las doce
públicas, después las quince propias, y nunca dos tandas seguidas sin esperar.

**Cómo lo verificamos.** Corrimos los 15 casos contra n8n y Gemini reales y
comparamos los estados antes y después
(`docs/evidencias/estado_casos_extra_linea_base.json` y
`estado_casos_extra_final.json`). Resultado: 12 públicas con 8 resueltas y 4
derivadas; 15 propias con 8 resueltas y 7 derivadas; 27 en total, 16 `resolved` y
11 `needs_review`, sin errores. Las 23 pruebas pasaron.

**Uso de IA.** El bot, los casos y los cambios de prompt se generaron con
asistencia. Lo que no delegamos fue la verificación: cada cambio se ejecutó, se
comparó contra la base y se repitió el conjunto completo. El prompt v4 sin la
regla de casos excepcionales se descartó porque rompía la `005`.

**Para la próxima.** Que las tres puedan instalarlo sin ayuda.

### 2/12 — Sesión 6: que cualquiera lo pueda instalar

Hasta acá, para probar el sistema había que importar el workflow a mano, crear la
credencial y copiar la configuración. Nos pareció demasiada fricción para la
defensa y para que Abigail y Estela lo probaran en sus PCs, así que escribimos
`preparar.py`.

**Qué hace.** Comprueba Docker, levanta n8n con `docker compose up -d --wait`,
crea `config.json`, pide la clave de Gemini sin mostrarla, la importa cifrada como
credencial, importa y activa `workflow.json`, y espera a que la URL de producción
responda. La primera vez se detiene para que se cree la cuenta local de n8n; en
la segunda ejecución termina todo. Con `--probar` manda una consulta real.

**Qué decidimos.** La clave nunca se escribe en el repositorio ni en un archivo
versionado: se pasa al contenedor, se importa y el temporal se borra. El script
es idempotente: si el workflow ya existe lo actualiza y, si se ejecuta sin clave,
conserva la credencial que ya tenía. Lo hicimos en Python estándar para que
funcione igual en Windows, Linux y macOS, sin un `.bat` aparte.

**Qué nos costó.** Después de activar el workflow, n8n tarda unos segundos en
registrar la URL de producción y la primera consulta recibía 404. Agregamos una
espera que consulta el Webhook hasta que responde como activo. También
descubrimos que una segunda ejecución sin clave reimportaba el workflow sin
credencial y la perdía; lo corregimos conservando el workflow existente. Y la
salida redirigida se escribía en la codificación local, así que forzamos UTF-8,
como en `bot.py` y `processor.py`.

**Cómo lo verificamos.** Hicimos un clon limpio en una carpeta temporal y un
proyecto Docker aparte (`ch-alta`, puerto 5682) para no tocar el entorno real.
Primera ejecución: se detuvo pidiendo la cuenta. Segunda, con clave: credencial,
workflow activo y consulta real resuelta. Tercera, con `--sin-clave`: el bot
siguió respondiendo. La salida completa quedó en
`docs/evidencias/alta_automatica.txt`.

**Uso de IA.** El script y los textos se generaron con asistencia. Se probaron
ejecutando el flujo completo en el clon aislado, no leyendo el código.

**Para la próxima.** Que Abigail y Estela lo corran en sus PCs y anoten qué
vieron.

### 3/12 — Sesión 7: revisión cruzada y cierre técnico

Nos juntamos con una lista corta: cada una revisaba el artefacto de otra y
anotaba una observación concreta, no un “está bien”. La idea era encontrar antes
de la entrega lo que un lector externo iba a ver.

**Abigail — repositorio y documentación.** Revisó el README contra el repo y
confirmó los conteos que se repiten en la documentación: 12 consultas del
starter, 15 casos propios, 27 en el estado, 23 pruebas y 8+4 / 8+7 en los
resultados. Verificó que no hubiera `config.json`, `data/state.json` ni claves
versionadas, y que los enlaces de la documentación apuntaran a archivos
existentes. Lo que encontró fue más de proceso que de código: la bitácora tenía
cinco sesiones con “revisión pendiente” y `docs/revision-equipo.md` seguía sin
marcar, así que la entrega no estaba tan cerrada como parecía. Se escribieron las
sesiones de revisión y se dejó el plan de capturas; el registro de revisión quedó
para completar y firmar el 5/12. Lo que quedó flojo fue la evidencia visual: hoy
las pruebas están en texto y JSON, pero faltan capturas de la terminal, del
workflow activo y del nodo Gemini sin la clave a la vista. Quedó a su cargo antes
del 10/12.

**Estela — n8n, prompt y contenido.** Revisó el prompt contra la política: las
siete categorías, las cinco fuentes válidas y el detalle de que `horarios` es
categoría pero no fuente. Confirmó que la `005` se resuelve y la `021` se deriva
con el prompt v5, y que las respuestas derivadas explican el motivo. Revisó los
15 casos propios y no encontró regresiones nuevas en el conjunto público.
También verificó que el workflow estuviera activo y que la URL de producción
fuera la correcta, no la de prueba.

**Alejo — cierre técnico.** Hizo la auditoría final del repositorio y de la
instalación. Encontró que `preparar.py --probar` enviaba la consulta de prueba
con `urllib` en lugar de `call_n8n`, así que lo cambió para que haya un solo
transporte hacia el Webhook, igual que en el bot y el procesador. También
comprobó que el contenedor levantara después de un reinicio de la máquina y que
`preparar.py --sin-clave` conservara la credencial. Las 23 pruebas siguieron
pasando.

**Lo que corregimos en esta sesión.** La bitácora, que tenía cinco sesiones con la
revisión pendiente; el uso de `call_n8n` en la verificación; y la confirmación de
los conteos. El cambio de código quedó en el commit `e36fa3f`, publicado en
`main`. El registro de revisión quedó para completar y firmar el 5/12.

**Lo que quedó pendiente.** Las capturas de Abigail, la prueba de las dos en sus
PCs, las firmas de `docs/revision-equipo.md` y el ensayo de la demo. Nada de eso
es código: es la parte que se evalúa en la defensa y en la bitácora.

## Estado del proyecto al 3/12

| Artefacto | Estado |
|---|---|
| `processor.py`, `bot.py`, `preparar.py` | Completos; 23 pruebas automáticas OK |
| Workflow de n8n | 7 nodos, prompt v5 embebido, activo en `/webhook/consultas` |
| Integración real | 27 consultas: 16 `resolved`, 11 `needs_review`, 0 errores |
| Repositorio | Público, `main` al día en `e36fa3f`, sin claves ni estados |
| Documentación | README, diseño, pruebas, guía de uso, presentación y evidencias |
| Bitácora | 7 sesiones, con decisiones, errores y verificaciones |
| Revisión del equipo | En curso; faltan firmas y capturas |
| Demo y video | Pendientes de ensayo y grabación |
| Cierre | Tag `v1.0` el 14/12 y entrega el 15/12 |

## Próximos hitos

| Fecha | Qué | Quién |
|---|---|---|
| 4/12 | Probar `preparar.py` y el bot en las PCs de Abigail y Estela; guardar capturas | Abigail y Estela |
| 5/12 | Completar y firmar `docs/revision-equipo.md`; congelar el contenido de la documentación | Equipo |
| 6–7/12 | Primer ensayo cronometrado de la demo; ajustar el guion | Equipo |
| 8/12 | Segundo ensayo con preguntas; grabar el video de respaldo | Equipo |
| 9–10/12 | Repasar el banco de preguntas de defensa; cada una explica el artefacto de otra | Equipo |
| 11/12 | Revisión final de enlaces, conteos y evidencias | Abigail |
| 12/12 | Verificación desde un clon limpio y corrida de las 23 pruebas | Alejo |
| 13/12 | Repaso general y plan B con el mock | Equipo |
| 14/12 | Congelar el repositorio y etiquetar `v1.0` | Abigail |
| 15/12 | Entrega | Equipo |

## Pendientes por persona

- **Abigail:** capturas de terminal y de n8n, revisión de enlaces, tag `v1.0` y
  control de la entrega.
- **Estela:** probar el alta en su PC, confirmar que el modelo previsto esté
  disponible con su clave y revisar el prompt una última vez.
- **Alejo:** video de respaldo, verificación final desde el clon y acompañar las
  pruebas de las dos.

## Sobre el uso de IA

La IA estuvo en casi todas las sesiones: para revisar el starter, proponer el
diseño, escribir el esqueleto del procesador, armar el workflow, redactar el
prompt, generar el bot y ordenar la documentación. Lo que no hizo fue decidir por
nosotras. Cada propuesta se ejecutó, se comparó con la base documental y, cuando
falló, se descartó y quedó registrada. Los ejemplos más claros fueron el
`thinkingBudget` que el modelo rechazaba, el cuerpo del Webhook que llegaba como
texto y el prompt v4 que arreglaba la `021` pero rompía la `005`.

Esa es, en el fondo, la razón de esta bitácora: que se pueda ver no solo qué
quedó, sino qué probamos, en qué nos equivocamos y cómo lo comprobamos.
