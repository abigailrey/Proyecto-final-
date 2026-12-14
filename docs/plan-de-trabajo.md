# Plan de trabajo por días

Fechas reales, con entrega el **martes 15 de diciembre de 2026**. La bitácora se
completa al final de cada sesión con la plantilla del final de este documento.

## Qué tenemos que hacer, en una frase

Un programa en Python lee consultas de texto, las manda a un workflow de n8n que
consulta la documentación del Centro Horizonte con Gemini, y guarda la respuesta
o la derivación a revisión humana en un JSON, sin volver a procesar lo ya
resuelto.

## Reglas del juego (para no salirnos del alcance)

- Solo biblioteca estándar de Python, UTF-8.
- n8n 2.46.5 en Docker, con la documentación montada en solo lectura.
- Gemini `gemini-3.5-flash-lite` con la capa gratuita.
- Nada de RAG, embeddings, agentes, base de datos, correo, interfaz gráfica ni
  despliegue público.
- Solo datos sintéticos. Nunca subir claves, `config.json` real ni el volumen de n8n.

## Organización

El equipo lo forman Abigail Rey, Alejo Fernández y Estela Barreto. No trabajamos
por compartimentos: todos pasamos por el diseño, el código, el workflow, el
prompt, las pruebas y la documentación, y las responsabilidades fueron rotando.

Para la defensa, los tres tenemos que poder explicar el recorrido completo:
diseño y decisiones, persistencia y validación del contrato, cómo se arma el
prompt, por qué se deriva una consulta y qué pasa ante un fallo técnico.

## Calendario

| Fecha | Día | Objetivo | Artefacto que queda |
|---|---|---|---|
| mar 1/12 | 1 | Revisión, diseño y procesador | `docs/diseno.md`, `processor.py`, primeras pruebas |
| mié 2/12 | 2 | Entorno real | n8n 2.46.5 andando y credencial de Gemini |
| jue 3/12 | 3 | Workflow y prompt | `workflow.json` publicado y una consulta respondida |
| vie 4/12 | 4 | Integración y línea de base | Las 12 consultas en `data/state.json` |
| sáb 5/12 | 5a | Casos propios y chequeos técnicos | Tablas B, C y A completas en `docs/pruebas.md` |
| dom 6/12 | 5b | Mejora y comparación | Antes/después de las 12 |
| lun 7/12 | 6 | Cierre de artefactos | README final, bitácora y presentación |
| 8–14/12 | — | Colchón: ensayo, correcciones y revisión | Entrega revisada |
| mar 15/12 | — | **Entrega** | Repositorio y documentación |

### Día 1 — martes 1/12: revisión y diseño (hecho)

- [x] Leer el starter completo y la especificación.
- [x] Definir responsabilidades de Python, n8n y Gemini.
- [x] Escribir `docs/diseno.md` y la primera entrada de la bitácora.
- [x] Implementar `processor.py` y probarlo con un Webhook falso.
- [x] Dejar los tres casos propios en `inbox_extra/`.

**Evidencia:** `docs/diseno.md`, `docs/bitacora.md`, `docs/pruebas.md` (sección A).

### Día 2 — miércoles 2/12: entorno real (hecho)

- [x] Instalar Docker Desktop y habilitar WSL2.
- [x] `docker compose up -d --wait` y `docker compose ps`.
- [x] Verificar `n8n --version` (2.46.5) y `/files/knowledge/knowledge_base.md`.
- [x] Crear la cuenta local de n8n.
- [x] Crear la credencial de Gemini y probarla.
- [x] Anotar en la bitácora cualquier problema y cómo se resolvió.

**Evidencia:** salida de los comandos y captura de la credencial en verde (sin
mostrar la clave).

### Día 3 — jueves 3/12: workflow y prompt (adelantado el 2/12)

- [x] Importar `workflow.json` y seleccionar la credencial en el nodo de Gemini.
- [x] Revisar el prompt: documento completo, política y esquema JSON.
- [x] Probar una consulta con la URL de prueba.
- [x] Publicar el workflow y usar la URL de producción.
- [x] Probar una consulta resuelta y una derivada.

**Evidencia:** `workflow.json`, captura de una ejecución correcta.

### Día 4 — viernes 4/12: integración y línea de base (adelantado el 2/12)

- [x] Configurar `config.json` con la URL de producción.
- [x] Ejecutar `python processor.py` con las doce consultas.
- [x] Verificar `data/state.json` y comparar con lo esperado.
- [x] Ejecutar de nuevo: no debe reenviar nada.
- [x] Agregar una consulta nueva y comprobar que solo procesa esa.

**Evidencia:** `docs/pruebas.md` (sección D), estado y salida de terminal.

### Día 5 — sábado 5/12 y domingo 6/12: pruebas y mejora (adelantado el 2/12)

- [x] Probar `consulta_013`, `014` y `015` y contrastar con la documentación.
- [x] Comprobar: consulta vacía, estado corrupto, fallo de conexión y contrato roto.
- [x] Identificar un problema real de las respuestas.
- [x] Cambiar el prompt o el workflow para corregirlo.
- [x] Repetir las doce y comparar antes/después.

**Evidencia:** `docs/pruebas.md` (secciones A, C y comparación).

### Día 6 — lunes 7/12: cierre y defensa

- [x] README final con integrantes, comandos y limitaciones.
- [x] Revisar que no haya claves ni datos reales.
- [x] Completar la bitácora con contribuciones y uso de IA.
- [x] Preparar la demo: una resuelta, una derivada, un fallo recuperado.
- [x] Agregar el bot por terminal y los quince casos propios.
- [x] Ensayar la exposición con los tres integrantes.
- [x] Subir todo al repositorio y probar desde una copia limpia.

**Evidencia:** repositorio, `presentacion/README.md`, ensayo.

### Colchón — 8 al 14/12

- Repetir el ensayo completo con los tres.
- Alta probada en las tres PC (Abigail el 6/12; las otras dos confirmadas el 10/12).
- Corregir respuestas flojas del modelo y volver a medir.
- Revisar que cada integrante pueda explicar cualquier artefacto.
- Verificar la entrega desde un clon limpio del repositorio.
- Congelar el repositorio el 14/12 y no subir cambios el día de la entrega.

**Cierre 13/12.** En la reunión final dejamos todo listo, probamos en cada PC,
armamos la presentación y recorrimos cada paso. No se harán más pruebas ni
cambios: el repositorio se congeló el 14/12 con el tag `v1.0` y la entrega es el
15/12.

## Relación con las tareas de la plataforma

| Tarea | Día |
|---|---|
| 0. Analizar y diseñar | 1 |
| 1. Preparar y verificar el entorno | 1–2 |
| 2. Implementar el procesador | 1 |
| 3. Construir el workflow | 3 |
| 4. Integrar y ejecutar | 4 |
| 5. Probar y mejorar | 5 |
| 6. Consolidar la entrega | 6 y colchón |

## Entrada corta para la bitácora (copiar y completar)

```text
### [fecha] — Sesión N: [título]
- Participantes:
- Propósito:
- Cambios realizados y evidencia:
- Decisiones y motivos:
- Dificultades y cómo se investigaron:
- Uso de IA y cómo se verificó:
- Material corregido o descartado:
- Próximos pasos y responsables:
```

## Lista de entrega

- [x] `README.md`
- [x] `preparar.py`
- [x] `processor.py`
- [x] `bot.py`
- [x] `http_client.py`
- [x] `compose.yaml`
- [x] `config.example.json`
- [x] `workflow.json`
- [x] `knowledge/knowledge_base.md`
- [x] `inbox/consulta_*.txt`
- [x] `docs/diseno.md`
- [x] `docs/bitacora.md`
- [x] `docs/pruebas.md`
- [x] `docs/guia-uso.md`
- [x] `presentacion/README.md`

Estado al 2/12: los artefactos están completos y la integración funciona. El alta
desde un clon limpio quedó automatizada en `preparar.py` y verificada en un
proyecto Docker aparte (`docs/evidencias/alta_automatica.txt`). Queda el ensayo
con los tres integrantes y la publicación en el repositorio, que se verifica
desde una copia limpia.
