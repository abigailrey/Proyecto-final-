# Bitácora del equipo

## Integrantes y acuerdos

| Integrante | Rol inicial | Responsabilidades |
|---|---|---|
| Abigail Rey | Coordinación y documentación | Repositorio, bitácora, README, presentación y control de entregables |
| Alejo Fernández | Python y entorno | `processor.py`, validación, persistencia, Docker/entorno y credencial de Gemini |
| Estela Barreto | n8n y prompt | Workflow, lectura de la base documental, prompt y pruebas de contenido |

> Los roles son la propuesta inicial y se confirman en la sesión 2. La nota es
> una sola para el equipo: cada integrante debe poder explicar también el
> artefacto de las demás.

Acuerdos iniciales:

- **Fecha límite de entrega: 15 de diciembre de 2026.**
- Trabajo en ramas cortas y revisión cruzada antes de integrar a `main`.
- Toda decisión técnica se registra acá con su motivo, no solo en el chat.
- Ningún integrante sube claves, `config.json` real ni el volumen de n8n.
- La clave de Gemini es personal: se carga en n8n y no se comparte por chat.
- Antes de la defensa, cada integrante debe poder explicar el artefacto de otra.
- El plan por días y la plantilla de entrada están en `docs/plan-de-trabajo.md`.

## Registro de trabajo

### 2026-12-01 — Sesión 1: revisión del starter y arranque

- **Participantes:** Alejo Fernández, Abigail Rey y Estela Barreto (acuerdos
  iniciales y revisión del alcance).
- **Propósito:** entender el alcance completo, verificar el entorno y dejar la
  base reproducible del proyecto.
- **Cambios realizados y evidencia asociada:**
  - Revisión de los 25 archivos del starter y verificación de que la extracción
    coincide byte a byte con el ZIP original (MD5).
  - Creación de la carpeta raíz del proyecto (`centro-horizonte/`) a partir del
    starter, sin modificar el material original.
  - `processor.py` con lectura de configuración, validación del contrato,
    persistencia atómica y manejo de los cuatro casos técnicos.
  - `tests/mock_webhook.py` para probar el procesador sin Docker ni Gemini.
  - `docs/diseno.md` con el recorrido y las decisiones iniciales.
  - `inbox_extra/` con tres casos propios (ambigua, multi-parte, fuera de alcance).
- **Decisiones y motivos:** ver `docs/diseno.md`, sección «Decisiones».
- **Dificultades y cómo se investigaron:**
  - Docker no está instalado en el equipo de desarrollo; se verificó con
    `docker --version` y la ausencia de `C:\Program Files\Docker`. Se decidió
    avanzar con el mock y dejar el workflow para cuando Docker esté disponible.
  - El ZIP del starter no estaba en la carpeta del proyecto; se localizó en
    `Downloads` y se comprobó la integridad de la extracción.
  - Todos los `.txt` del inbox terminan en salto de línea, así que la detección
    de consulta vacía usa `.strip()`.
  - `especificacion_tecnica.md` usa CRLF y el resto LF; no afecta la ejecución.
- **Uso de IA y cómo se verificó:** se usó un asistente de IA para revisar el
  starter, proponer el diseño y generar el esqueleto de `processor.py`, el mock
  y esta documentación. El equipo debe revisar el código línea por línea y
  ejecutar las pruebas antes de la defensa; lo generado no se acepta sin
  verificación.
- **Material generado que se corrigió o descartó:** [completar cuando el equipo
  revise]. Se descartó explícitamente la idea de usar RAG/embeddings o de que
  Python llame directo a Gemini: la consigna pide que n8n integre el modelo.
- **Próximos pasos y responsables:**
  1. Instalar Docker Desktop y levantar n8n (equipo).
  2. Crear la cuenta local y la credencial de Gemini (equipo).
  3. Importar/construir el workflow y publicarlo (n8n).
  4. Ejecutar la integración con las doce consultas y registrar resultados (Python).

### 2026-12-02 — Sesión 2: entorno real y workflow

- **Participantes:** Alejo Fernández (instalación, cuenta local y credencial de
  Gemini); verificación técnica y documentación asistidas.
- **Propósito:** dejar n8n operativo con la documentación montada y la credencial
  de Gemini, y preparar el workflow.
- **Cambios realizados y evidencia asociada:**
  - Docker Desktop instalado y funcionando: `Docker version 29.10.1` y
    `Docker Compose version v5.8.1`; `docker run --rm hello-world` respondió
    «Hello from Docker!».
  - `docker compose up -d --wait` dejó el contenedor
    `centro-horizonte-n8n-1` en estado `Up (healthy)`, con `n8n 2.46.5`
    (`docker compose exec n8n n8n --version`) en `127.0.0.1:5678`.
  - La documentación está disponible dentro del contenedor:
    `/files/knowledge/knowledge_base.md` (3020 bytes, montaje de solo lectura).
  - Cuenta local de n8n creada y credencial «Google Gemini(PaLM) Api account»
    guardada el 2/12.
  - `workflow.json` generado con siete nodos y el prompt embebido
    (`tools/prompt.txt` es la fuente editable, `tools/build_workflow.py` el
    generador).
- **Decisiones y motivos:**
  - Se usa el nodo **Google Gemini v1.2** con `jsonOutput` y
    `includeMergedResponse`, tras revisar el código del nodo dentro del
    contenedor: con esa combinación el texto del modelo queda en
    `mergedResponse` y evita parsing frágil.
  - El prompt se genera desde un archivo de texto y se embebe en el workflow,
    para poder revisarlo y modificarlo sin editar el JSON a mano.
  - El `id` se inyecta desde el nodo Webhook en el normalizador: no se confía en
    que el modelo lo repita.
- **Dificultades y cómo se investigaron:**
  - La terminal de verificación no encontraba `docker` hasta reiniciarla; se usó
    la ruta completa del binario.
  - Git Bash convertía `/files/...` en `C:/Program Files/Git/files/...`; se
    resolvió con `MSYS_NO_PATHCONV=1`.
  - El nodo «Read/Write Files from Disk» muestra un aviso de que solo accede a
    `/home/node`; se confirmó que no aplica porque `compose.yaml` define
    `N8N_RESTRICT_FILE_ACCESS_TO: /files/knowledge`.
  - El nodo Gemini tiene `maxOutputTokens` en 16 por defecto; se subió a 2048
    para que las respuestas no se corten.
- **Uso de IA y cómo se verificó:** el prompt y el JSON del workflow se
  generaron con asistencia de IA. Se verificaron con: (a) revisión de la
  descripción real de cada nodo dentro del contenedor, (b) validación de
  sintaxis del código de los nodos con Node 24, y (c) nueve ejecuciones del
  normalizador con respuestas válidas e inválidas. Falta la prueba real contra
  Gemini, que se hace al importar el workflow.
- **Material generado que se corrigió o descartado:** el primer diseño del nodo
  Gemini usaba `simplify: false`; se descartó al comprobar que con
  `simplify: true` + `includeMergedResponse` el texto queda en un campo único y
  estable.
- **Próximos pasos y responsables:**
  1. Importar `workflow.json`, seleccionar la credencial y publicarlo (equipo).
  2. Probar una consulta contra la URL de producción y revisar la respuesta.
  3. Ejecutar el procesador con las doce consultas (Python).
  4. Completar `docs/pruebas.md` con los resultados reales.

### 2026-12-02 — Sesión 3: integración, depuración y mejora

- **Participantes:** Alejo Fernández (ejecución y credencial); revisión del
  equipo pendiente sobre `docs/pruebas.md`.
- **Propósito:** conectar Python con el workflow publicado, obtener la línea de
  base de las doce consultas y mejorarla con evidencia.
- **Cambios realizados y evidencia asociada:**
  - Workflow importado y publicado; credencial de Gemini asignada al nodo.
  - Primera prueba con `tests/probar_webhook.py`: devolvió `institucion`,
    `resolved` y la fuente correcta.
  - Línea de base de las doce consultas: 9 `resolved` y 3 `needs_review`
    (`docs/evidencias/estado_linea_base.json`).
  - Segunda corrida: 12 omitidas, sin nuevas solicitudes.
  - Consulta nueva `consulta_013`: se procesó sola, sin repetir las anteriores.
  - Mejora del prompt en dos iteraciones (regla de ausencia de información y
    regla de fuera de alcance). Resultado final: 8 resueltas y 4 derivadas, que
    coincide con lo esperado (`docs/evidencias/estado_final.json`).
- **Decisiones y motivos:**
  - Se quitó `thinkingBudget: 0` del nodo Gemini porque el modelo lo rechaza con
    400. No afecta la calidad de la respuesta.
  - El `id` y la pregunta se leen del Webhook aceptando que el cuerpo llegue
    como objeto o como texto, porque en esta versión de n8n llegó como texto.
  - Se conservaron los dos cambios de prompt: cada uno corrigió un caso y se
    verificó repitiendo las doce consultas completas.
- **Dificultades y cómo se investigaron:**
  - HTTP 500 con «Request contains an invalid argument»: se revisó el código del
    nodo Gemini dentro del contenedor y se aisló la opción no admitida.
  - Respuesta sin `id` y pregunta vacía: se inspeccionó la ejecución guardada en
    la base de n8n y se comprobó que `body` llegaba como texto al nodo Code.
  - HTTP 429 «RESOURCE_EXHAUSTED»: la capa gratuita permite 15 solicitudes por
    minuto; se esperó 65 s y el reintento resolvió la consulta pendiente.
  - Los cambios por CLI no toman efecto con n8n en ejecución: se reinició el
    contenedor después de cada importación.
- **Uso de IA y cómo se verificó:** el prompt y los nodos se generaron con
  asistencia de IA. Cada cambio se verificó con ejecuciones reales contra Gemini,
  inspección de la respuesta guardada y comparación con el resultado esperado
  definido antes de ejecutar.
- **Material generado que se corrigió o descartado:** se descartó el primer
  diseño del nodo Gemini (con `thinkingBudget`) y la primera lectura del Webhook
  (sin `JSON.parse`). Ambos quedaron registrados como incidencias en
  `docs/pruebas.md`.
- **Próximos pasos y responsables:**
  1. Revisar en equipo las respuestas y firmar el registro de pruebas.
  2. Actualizar README y presentación con los resultados finales.
  3. Preparar la demo de una resuelta, una derivada y un fallo recuperado.
  4. Verificar la entrega desde un clon limpio del repositorio.

### 2026-12-02 — Sesión 4: publicación y verificación desde cero

- **Participantes:** Alejo Fernández (publicación y verificación); revisión de
  Abigail Rey y Estela Barreto pendiente.
- **Propósito:** dejar la entrega en el repositorio y comprobar que se puede
  reproducir desde una copia limpia, sin depender de archivos locales.
- **Cambios realizados y evidencia asociada:**
  - Se inicializó el repositorio local en la rama `main`, se agregó el remoto
    `https://github.com/abigailrey/Proyecto-final-.git` y se publicó el primer
    commit con todo el proyecto.
  - Se clonó el repositorio en una carpeta temporal vacía. El clon contiene
    `README.md`, `processor.py`, `workflow.json`, `compose.yaml`,
    `config.example.json`, la documentación, las 12 consultas y los 3 casos
    propios.
  - En el clon se copió `config.example.json`, se apuntó al Webhook falso y se
    ejecutó el procesador: 12 resueltas en la primera corrida y 12 omitidas en la
    segunda, sin errores.
  - `python -m py_compile` pasó para `processor.py`, `http_client.py`, el mock y
    el generador del workflow.
  - Se agregó `tests/test_processor.py` con 15 pruebas automáticas de validación,
    persistencia, reintento y errores; todas pasan con `unittest`.
  - Se guardaron evidencias de entorno, de una respuesta real del Webhook, de la
    corrida sin reenvío y de las pruebas automáticas en `docs/evidencias/`.
- **Decisiones y motivos:**
  - Se versiona `config_prueba.json` porque solo apunta al Webhook falso y no
    contiene claves; permite repetir las pruebas técnicas sin editar archivos.
  - Se versionan los estados de evidencia (`docs/evidencias/`) pero no
    `data/state.json` ni `config.json`, que quedan ignorados por git.
  - El `workflow.json` se versiona sin credenciales embebidas: la credencial se
    selecciona al importarlo, así no se filtra la clave.
- **Dificultades y cómo se investigaron:**
  - El repositorio remoto existía pero estaba vacío y la carpeta local no era un
    repositorio git; se inicializó y se publicó la rama `main`.
  - La evidencia de la línea de base tenía 13 entradas porque se copió después de
    probar `consulta_013`; se corrigió a las 12 del starter para que coincida con
    la tabla documentada.
- **Uso de IA y cómo se verificó:** la revisión de archivos, el chequeo de
  secretos y el guion de la prueba desde el clon se hicieron con asistencia de IA.
  Se verificaron ejecutando el clon real y comparando los conteos (12 resueltas,
  luego 12 omitidas) y la lista de archivos versionados.
- **Material generado que se corrigió o descartado:** se descartó la idea de
  versionar el estado real y la configuración local; se reemplazaron por
  `config_prueba.json` y por las evidencias de solo lectura.
- **Próximos pasos y responsables:**
  1. Revisar el repositorio las tres integrantes y confirmar que cada una puede
     explicar los artefactos (equipo).
  2. Ensayar la demo completa, incluyendo el fallo con el mock (equipo).
  3. Congelar el repositorio el 14/12 y entregar el 15/12 (coordinación).

### 2026-12-02 — Sesión 5: bot por terminal, más casos y nueva mejora

- **Participantes:** Alejo Fernández (implementación y ejecución); revisión de
  Abigail Rey y Estela Barreto pendiente.
- **Propósito:** que el sistema se pueda usar como bot conversacional por
  terminal, ampliar la cobertura de consultas y corregir un caso real de
  derivación.
- **Cambios realizados y evidencia asociada:**
  - Se agregó `bot.py`: modo interactivo (`python bot.py`) y modo de una sola
    consulta (`--once`). Muestra la respuesta con fuentes o el mensaje «Derivo
    tu consulta al área humana». Registra la conversación en
    `data/terminal_log.jsonl` (ignorado por git).
  - Se agregaron doce casos propios (`consulta_016` a `027`), con lo que el
    proyecto queda con 15 casos propios y 27 consultas en total.
  - Resultado real: 12 públicas (8 resueltas, 4 derivadas) y 15 propias
    (8 resueltas, 7 derivadas), sin errores.
  - Se agregaron 8 pruebas del bot; el total sube a **23 pruebas automáticas**,
    todas OK.
  - Se actualizaron README, `docs/pruebas.md`, `inbox_extra/README.md` y se creó
    `docs/guia-uso.md` para que las compañeras puedan usar el sistema.
- **Decisiones y motivos:**
  - El bot usa el mismo Webhook y el mismo validador que el procesador, para no
    duplicar la lógica ni saltear el contrato.
  - El aviso de derivación se muestra siempre en el texto del bot, aunque el
    modelo no lo repita en `reason`.
  - Se agregaron casos de todas las categorías para probar la política, no solo
    el formato JSON.
- **Dificultades y cómo se investigaron:**
  - `consulta_021` («¿Se puede pagar en cuotas?») devolvía `resolved` usando «no
    hay información publicada» como si fuera una negación. Se agregó el ejemplo
    al prompt (v4).
  - El cambio v4 hizo que `consulta_005` («¿Cómo consigo la constancia?») se
    derivara por la mención de «casos administrativos excepcionales». Se repitió
    el conjunto público, se detectó la regresión y se agregó una regla sobre
    casos excepcionales (v5).
  - La cuota de Gemini obligó a esperar 70 s antes de repetir el conjunto
    completo para no mezclar resultados con errores 429.
- **Uso de IA y cómo se verificó:** el bot, los casos y los cambios de prompt se
  generaron con asistencia de IA. Se verificaron con ejecuciones reales contra
  n8n y Gemini, con las 23 pruebas automáticas y comparando el estado antes y
  después (`docs/evidencias/estado_casos_extra_linea_base.json` y
  `estado_casos_extra_final.json`).
- **Material generado que se corrigió o descartado:** se descartó el prompt v4
  sin la regla de casos excepcionales porque rompía `consulta_005`. Se conservó
  el cambio de `consulta_021` con la corrección posterior.
- **Próximos pasos y responsables:**
  1. Probar el bot las tres integrantes y anotar qué preguntas usarán en la demo
     (equipo).
  2. Revisar `docs/guia-uso.md` y `docs/revision-equipo.md` (Abigail y Estela).
  3. Ensayar la demo con una consulta resuelta, una derivada y un fallo
     recuperado (equipo).

### 2026-12-02 — Sesión 6: alta automática desde el clon

- **Participantes:** Alejo Fernández (implementación y verificación); revisión de
  Abigail Rey y Estela Barreto pendiente.
- **Propósito:** que cualquier integrante pueda ver el sistema en su PC con el
  mínimo de pasos: clonar y ejecutar un comando, sin importar archivos ni editar
  configuración a mano.
- **Cambios realizados y evidencia asociada:**
  - Se agregó `preparar.py`, que comprueba Docker, levanta n8n, crea
    `config.json`, guarda la credencial de Gemini cifrada, importa y activa
    `workflow.json`, y espera a que el Webhook responda.
  - La única intervención manual es crear la cuenta local de n8n la primera vez
    y pegar la clave de Gemini cuando el script la pide.
  - Se fijó el nombre del proyecto Compose para que el contenedor y el volumen
    tengan un nombre estable (`centro-horizonte-n8n-1`).
  - Se actualizaron README, `docs/guia-uso.md`, `docs/pruebas.md` (sección G),
    `docs/plan-de-trabajo.md`, `docs/revision-equipo.md`, la presentación y el
    inventario de evidencias.
- **Decisiones y motivos:**
  - La clave se pide por teclado, se copia al contenedor y se importa cifrada;
    nunca se escribe en el repositorio ni en un archivo versionado.
  - El script es idempotente: si el workflow ya existe, lo actualiza; si no hay
    clave nueva, conserva la credencial existente.
  - Se prefirió un script en Python estándar antes que un `.bat` o `.ps1` para
    que funcione igual en Windows, Linux y macOS.
- **Dificultades y cómo se investigaron:**
  - Después de activar el workflow, n8n tarda unos segundos en registrar la URL
    de producción y la primera consulta recibía 404. Se agregó una espera que
    consulta el Webhook hasta que responde como activo.
  - Una segunda ejecución sin clave reimportaba el workflow sin credencial y la
    perdía. Se cambió para conservar el workflow existente en ese caso.
  - La salida redirigida se escribía en la codificación local; se forzó UTF-8,
    como en `bot.py` y `processor.py`.
- **Uso de IA y cómo se verificó:** el script y los textos se generaron con
  asistencia de IA. Se verificaron con un clon limpio en una carpeta temporal y
  un proyecto Docker aparte (`ch-alta`, puerto 5682), sin tocar el entorno real:
  primera ejecución, alta con clave, consulta real resuelta, reejecución sin
  clave, bot y 23 pruebas. La salida completa está en
  `docs/evidencias/alta_automatica.txt`.
- **Material generado que se corrigió o descartado:** se descartó pedir la clave
  por argumento de línea de comandos (queda en el historial) como opción
  principal; se mantiene la variable de entorno y el ingreso oculto.
- **Próximos pasos y responsables:**
  1. Probar `python preparar.py` en las PCs de Abigail y Estela (ellas).
  2. Confirmar que pueden explicar qué hace cada paso del script (equipo).
  3. Ensayar la demo completa con el entorno recién preparado (equipo).
