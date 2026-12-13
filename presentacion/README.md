# Presentación y demostración

Demostración del sistema de consultas del Centro Horizonte para la defensa del
integrador. Duración objetivo: **10–12 minutos**, con 5 minutos de demo real.

Las **diapositivas** están en [`diapositivas.html`](diapositivas.html): seis
pantallas que siguen este guion (título, problema, arquitectura, demo, pruebas y
cierre). Se abre con doble clic en el navegador, sin internet ni dependencias.
Flechas o clic para pasar, `F` para pantalla completa y `Ctrl+P` para guardar
como PDF. Los textos de cada pantalla son un apoyo: la demo en vivo sigue siendo
el centro de la exposición.

Para proyectar o entregar directamente está [`diapositivas.pdf`](diapositivas.pdf)
(6 páginas, A4 horizontal, generado desde el HTML). Si se cambia algo en el HTML,
se vuelve a generar con Edge en modo sin cabeza:

```text
msedge --headless --disable-gpu --no-pdf-header-footer ^
  --print-to-pdf="presentacion\diapositivas.pdf" ^
  "file:///D:/Proyecto%20utec/centro-horizonte/presentacion/diapositivas.html"
```

## Antes de empezar (checklist de 2 minutos)

Si es una PC nueva, primero:

```text
git clone https://github.com/abigailrey/Proyecto-final-.git
cd Proyecto-final-
python preparar.py --probar
```

Para el día de la demo:

```text
docker compose up -d --wait
docker compose ps
curl http://127.0.0.1:5678/healthz
```

- [ ] n8n responde `{"status":"ok"}` y el contenedor está `healthy`.
- [ ] El workflow **Consultas Centro Horizonte** está **Active**.
- [ ] La credencial de Gemini está seleccionada en el nodo **Gemini**.
- [ ] `config.json` apunta a `http://127.0.0.1:5678/webhook/consultas`.
- [ ] `python bot.py --once "¿Qué cursos ofrece?"` responde con fuentes.
- [ ] Las 23 pruebas automáticas pasan.
- [ ] Si algo se desconfiguró, `python preparar.py` lo vuelve a dejar listo sin
      perder el estado de las consultas.
- [ ] Hay conexión a internet y cuota disponible (no ejecutar 15 consultas
      seguidas: el límite gratuito es 15 por minuto).
- [ ] Terminal con fuente grande y `data/state.json` cerrado en el editor.

Para una demo desde cero, borrar `data/state.json` antes de empezar (es un
archivo local ignorado por git). Para la demo de persistencia, conservarlo. La
demo de fallo usa `data/state_prueba.json`, independiente del estado real:
borrarlo antes de empezar esa parte.

## Guion

### 1. Problema y alcance — 1 min

Centro Horizonte recibe consultas administrativas. Algunas se responden con la
documentación institucional; otras son ambiguas, piden datos que no están
publicados o quedan fuera del alcance. El sistema responde solo con evidencia o
deriva a una persona, y nunca inventa.

Aclarar lo que **no** hace: no usa RAG, embeddings, agentes, base de datos,
correo ni interfaz gráfica. Es un prototipo local con datos sintéticos.

### 2. Arquitectura y decisiones — 2 min

```text
bot.py (terminal) ─┐
                   ├→ Webhook n8n → Gemini → JSON → validación → respuesta
inbox/*.txt → processor.py ─┘                              └→ data/state.json
```

- **Python** recibe la consulta (por terminal o desde el inbox), envía
  `{"id","question"}`, valida el contrato y muestra el resultado. El procesador
  además persiste el estado de forma atómica. No llama a Gemini directamente.
- **n8n** lee la documentación montada en solo lectura, arma el prompt, llama a
  Gemini y normaliza la respuesta a los seis campos.
- **Gemini** clasifica y redacta usando solo el documento; el `id` lo inyecta el
  Webhook, no se confía en el modelo.

Decisiones para justificar: por qué el estado guarda `error` y no
`needs_review` ante fallos técnicos; por qué se omiten las finalizadas; por qué
una fuente inválida o duplicada se descarta; por qué el prompt se genera desde
`tools/prompt.txt`.

### 3. Demostración — 5 min

**a) Consulta resuelta.** Abrir el bot:

```text
python bot.py
```

Preguntar:

```text
¿Qué cursos ofrece el Centro Horizonte y cuánto duran?
```

Mostrar la respuesta con los tres cursos, sus duraciones y `Fuentes: cursos`.
Luego escribir `salir`. El dato está literal en `knowledge/knowledge_base.md`.

**b) Consulta derivada.** Sin entrar al modo conversación:

```text
python bot.py --once "¿Hay becas o descuentos para los cursos?"
```

Mostrar: «No tengo información suficiente… Derivo tu consulta al área humana»,
el motivo y las fuentes consultadas. La política exige no inventar cuando la
documentación no alcanza.

**c) Fallo técnico y recuperación.** Sin depender de la red, usar el mock. En una
terminal:

```text
python tests/mock_webhook.py --port 18765 --mode http_500
```

En otra, borrar el estado de prueba y ejecutar:

```text
rm -f data/state_prueba.json
python processor.py --config config_prueba.json
```

Mostrar que las consultas quedan en `error` con `attempts: 1` y que el motivo es
el HTTP 500. Detener el mock, levantarlo en modo `ok` y ejecutar de nuevo:

```text
python tests/mock_webhook.py --port 18765 --mode ok
python processor.py --config config_prueba.json
```

Solo se reintentan las que estaban en `error`. Mencionar el caso real: durante la
integración una consulta quedó en `error` por cuota 429 y el reintento la
resolvió, sin tocar las demás.

**d) Persistencia.** Ejecutar `python processor.py` con las doce consultas ya
procesadas y mostrar el resumen: **12 omitidas, 0 solicitudes**. Abrir
`data/state.json` y mostrar una entrada `resolved` y una `needs_review`.

### 4. Pruebas y mejora — 2 min

- Línea de base de las 12 públicas: 9 resueltas y 3 derivadas.
- Primer problema: `consulta_011` («¿Habrá cursos presenciales en enero de 2027?»)
  se respondía `resolved` usando «no se publica información» como si fuera una
  negación. Se corrigió el prompt y pasó a `needs_review`.
- Segundo problema: `consulta_015` (servicios bancarios y migratorios) daba
  `resolved`; se agregó la regla de `fuera_de_alcance` y pasó a `needs_review`.
- Tercer problema: `consulta_021` («¿Se puede pagar en cuotas?») daba `resolved`
  usando «no hay información publicada» como negación. Se corrigió, pero el primer
  intento derivó también `consulta_005` («¿Cómo consigo la constancia?»). Se
  detectó la regresión al repetir el conjunto completo y se agregó una regla
  sobre casos excepcionales.
- Resultado final: **12 públicas con 8 resueltas y 4 derivadas**, y **15 casos
  propios con 8 resueltos y 7 derivados**, sin errores. Evidencia en
  `docs/evidencias/estado_casos_extra_final.json`.
- **23 pruebas automáticas** del procesador y del bot, todas OK.
- Fallos técnicos probados: inbox vacío, consulta vacía, conexión rechazada,
  HTTP 500, JSON inválido, contrato roto, estado corrupto y reintento. Todos en
  `docs/pruebas.md`, sección A.

### 5. Cierre — 1 min

- Limitaciones: ejecución manual, cuota gratuita de 15 solicitudes por minuto,
  categoría de la primera pregunta en consultas multi-tema.
- Próximos pasos: espera automática ante 429, más casos de prueba y revisión
  humana de las derivaciones.

## Orden de la exposición

El orden de abajo es solo para la demo: los tres participamos en todas las
etapas (diseño, código, workflow, prompt, pruebas y documentación), así que
cualquiera puede presentar cualquier bloque y los turnos se pueden cambiar sin
avisar.

| Bloque | Presenta en la demo |
|---|---|
| Problema, diseño y decisiones | Abigail Rey |
| Procesador Python y persistencia | Alejo Fernández |
| Workflow n8n, prompt y Gemini | Estela Barreto |
| Pruebas, mejora y cierre | Abigail Rey y Estela Barreto |

Si una pregunta cae fuera del turno, la responde quien la tenga más fresca y
después se complementa entre los tres.

## Comandos de respaldo

```text
docker compose up -d --wait
python bot.py
python bot.py --once "¿Hay becas o descuentos?"
python processor.py
python processor.py
copy inbox_extra\consulta_021.txt inbox\
python processor.py
python -m unittest discover -s tests -p "test_*.py"
```

## Preguntas probables y respuesta corta

| Pregunta | Respuesta |
|---|---|
| ¿Por qué no usa RAG? | La consigna lo prohíbe y el documento es pequeño (3 KB); se envía completo en el prompt. |
| ¿Qué pasa si Gemini falla? | n8n falla con HTTP 5xx, Python guarda `error` con `attempts` y reintenta en la corrida siguiente. Nunca se marca `needs_review` por un fallo técnico. |
| ¿Qué pasa si el estado está corrupto? | El programa aborta con código 2 y no sobrescribe el archivo, para no perder información. |
| ¿Cómo evitan que invente? | El prompt limita la respuesta a la documentación, exige fuentes válidas y el validador rechaza cualquier respuesta fuera del contrato. |
| ¿Por qué `horarios` no es fuente? | Es una categoría permitida, pero la especificación solo admite cinco identificadores de fuente y `horarios` no es uno de ellos. |
| ¿Qué pasa con una consulta vacía? | Se marca `error` sin llamar a n8n; el bot no envía nada. |
| ¿Por qué se deriva la 015? | Porque pide servicios que la institución no presta; la política indica derivar lo que está fuera del alcance. |
| ¿Qué diferencia hay entre el bot y el procesador? | El bot conversa por terminal; el procesador lee archivos y guarda estado. Ambos usan el mismo Webhook y el mismo validador. |
| ¿Se guardan las conversaciones? | Sí, en `data/terminal_log.jsonl`, que está ignorado por git; se puede desactivar con `--sin-registro`. |
| ¿Cómo se reparte el trabajo? | No hay reparto fijo: los tres pasamos por diseño, código, workflow, prompt, pruebas y documentación, y las responsabilidades fueron rotando. |
