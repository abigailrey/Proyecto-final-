# Diseño de la solución

## Problema y alcance

El Centro Horizonte recibe consultas administrativas por archivos de texto. El
prototipo debe responder **solo** con hechos explícitos de
`knowledge/knowledge_base.md` o derivar la consulta a una persona cuando la
información falta, la pregunta es ambigua, el tema está fuera de alcance o la
propia institución reserva la gestión a atención humana.

Queda fuera del alcance del prototipo: interfaz gráfica, correo electrónico,
base de datos externa, RAG, embeddings, agentes múltiples, despliegue público y
reintentos automáticos en bucle. Todo el trabajo usa datos sintéticos y se
ejecuta en local.

## Recorrido de una consulta

```text
inbox/consulta_00X.txt
   │ (1) leer en UTF-8 y quitar espacios extremos
   ▼
processor.py ──(2) POST {id, question} ──▶ n8n: Webhook /webhook/consultas
   │                                          │
   │                                          ├─ (3) leer /files/knowledge/knowledge_base.md
   │                                          ├─ (4) armar prompt (documento completo + política + esquema)
   │                                          ├─ (5) Gemini gemini-3.5-flash-lite → JSON
   │                                          ├─ (6) normalizar (id real, fuentes válidas, sin duplicados)
   │                                          └─ (7) Respond to Webhook
   │◀────────── (8) JSON con los seis campos ──┘
   ├─ (9)  validar el contrato
   ├─ (10) mostrar el resultado por terminal
   └─ (11) guardar data/state.json (escritura atómica)
```

Si en (5) o (6) algo falla, la ejecución de n8n termina en error y el Webhook
responde 5xx: el fallo técnico lo registra Python como `error`, nunca el modelo
como `needs_review`.

`bot.py` es una segunda entrada al mismo recorrido: recibe la consulta por
terminal, envía `{id, question}` al mismo Webhook y muestra la respuesta o el
aviso de derivación. No duplica la clasificación ni lee la base documental; usa
el mismo contrato y el mismo validador que el procesador por lotes.

## Responsabilidades

| Componente | Hace | No hace |
|---|---|---|
| **Python** (`processor.py` y `bot.py`) | Leen configuración, envían por HTTP, validan el contrato y muestran el resultado; el procesador además decide qué está pendiente y persiste el estado | No clasifican, no redactan respuestas, no leen la base documental |
| **n8n** | Recibe el Webhook, lee la documentación, construye el contexto, llama a Gemini, normaliza y responde | No guarda estado entre ejecuciones, no decide reintentos |
| **Gemini** | Clasifica el tema, aplica la política, redacta `answer` o `reason` y elige `sources` | No conoce el inbox, no persiste nada, no ve el `id` como autoridad |

## Política de estados aplicada

| Situación | Estado | Qué hace el sistema |
|---|---|---|
| Todas las partes se responden con hechos explícitos | `resolved` | `answer` no vacío, `reason` null, al menos una fuente real |
| Ambigua o falta información | `needs_review` | `answer` null y `reason` que explica qué falta |
| Varias preguntas y una requiere revisión | `needs_review` | Se deriva el conjunto; `reason` identifica la parte problemática |
| Fuera de alcance | `needs_review` | Categoría `fuera_de_alcance`; fuentes vacías o solo las que justifican la derivación |
| Fallo técnico (red, HTTP, JSON inválido, contrato incumplido) | `error` | Lo registra Python con motivo y `attempts`; se reintenta en la corrida siguiente |

Regla clave: **la ausencia de información no permite negar** que algo exista o
vaya a existir. Una negación explícita de la documentación (por ejemplo, «no se
ofrece certificación internacional») sí puede fundamentar una respuesta.

## Decisiones

1. **El estado vive en Python.** n8n y Gemini son sin memoria; el diccionario
   indexado por identificador se guarda en `data/state.json`. Alternativa
   descartada: guardar el estado en n8n, que no forma parte del contrato.
2. **El `id` no se delega al modelo.** El último nodo de n8n inyecta el `id`
   recibido por el Webhook, así una alucinación del modelo no rompe el contrato.
3. **Validación estricta en Python.** Se comprueban campos, tipos, valores
   permitidos, coincidencia de `id`, coherencia entre `status`, `answer`,
   `reason` y `sources`, y ausencia de duplicados. Cualquier incumplimiento
   produce `error` con el detalle y la respuesta cruda en `detail`, para poder
   analizarlo en las pruebas.
4. **Un intento por consulta y por ejecución.** Los `error` se reintentan en la
   próxima corrida, sin bucle interno. El contador `attempts` deja evidencia.
5. **Escritura atómica del estado** (archivo temporal + `os.replace`) y
   **aborto sin escritura** si el archivo existente está corrupto: nunca se
   sobrescribe silenciosamente.
6. **Consulta vacía = error local**, sin llamada a n8n. Se usa `.strip()` porque
   todos los `.txt` del starter terminan en salto de línea.
7. **`horarios` es categoría, no fuente.** La lista de fuentes se filtra contra
   las cinco secciones reales de la base documental.
8. **Prompt con el documento completo** (unos 3 KB, cabe sin problema), la
   política de respuesta y el esquema JSON exacto. Se pide temperatura baja y
   salida JSON para reducir variabilidad. Alternativa descartada: RAG o
   embeddings, innecesarios para este tamaño y fuera del alcance pedido.
9. **Categoría principal en consultas multi-tema:** se usa la del tema de la
   primera pregunta; si todas las partes son ajenas a la institución, se usa
   `fuera_de_alcance`.
10. **El bot reutiliza el mismo camino que el procesador.** `bot.py` no tiene
    una lógica paralela: envía al mismo Webhook, valida con `validar_respuesta`
    y muestra el mismo contrato. Así la demo por terminal y el procesamiento por
    lotes no pueden divergir. El bot agrega el mensaje explícito de derivación
    cuando el estado es `needs_review`.

## Organización del trabajo

| Actividad | Responsable | Revisión |
|---|---|---|
| Coordinación, bitácora y entrega | Abigail Rey | Estela Barreto |
| `processor.py` y pruebas técnicas | Alejo Fernández | Abigail Rey |
| Workflow n8n y prompt | Estela Barreto | Alejo Fernández |
| Pruebas de contenido y comparación antes/después | Abigail Rey y Estela Barreto | Alejo Fernández |

La distribución acordada y las contribuciones por sesión están en
`docs/bitacora.md`. Todos los integrantes deben poder explicar cualquier
artefacto, no solo el propio.
