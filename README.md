# Sistema inteligente de gestión de consultas — Centro Horizonte

Prototipo con forma de bot que procesa consultas administrativas del Centro
Horizonte (institución ficticia), las responde con evidencia de la documentación
institucional o las deriva a revisión humana, y conserva los resultados entre
ejecuciones. Se puede usar como bot interactivo por terminal o como procesador
por lotes sobre archivos.

## Integrantes

Abigail Rey, Alejo Fernández y Estela Barreto.

Los tres participamos en todas las etapas: diseño, implementación, workflow,
prompt, pruebas y documentación. El reparto fue rotando según lo que hacía falta;
no hubo partes cerradas ni “esto le toca a uno”.

Plan por días y organización del equipo:
[`docs/plan-de-trabajo.md`](docs/plan-de-trabajo.md).

Repositorio: <https://github.com/abigailrey/Proyecto-final->.

## Cómo funciona

```text
bot.py (terminal) ─┐
                   ├→ Webhook n8n → Gemini → JSON → validación → respuesta
inbox/*.txt → processor.py ─┘                              └→ data/state.json
```

1. `bot.py` pide una consulta por terminal y la envía al mismo Webhook; muestra
   la respuesta o el aviso de derivación al área humana.
2. `processor.py` lee `config.json`, recorre `inbox/*.txt` y usa el nombre del
   archivo sin extensión como identificador.
3. Omite las consultas que ya están `resolved` o `needs_review` y reintenta las
   que quedaron en `error`.
4. Envía `{"id", "question"}` al Webhook de n8n con `call_n8n` (`http_client.py`).
5. El workflow de n8n lee `/files/knowledge/knowledge_base.md`, arma el contexto,
   consulta a Gemini y devuelve los seis campos del contrato.
6. Python valida el contrato, muestra el resultado por terminal y, en el modo
   por lotes, guarda el estado de forma atómica en `data/state.json`.

Responsabilidades y decisiones: [`docs/diseno.md`](docs/diseno.md).

## Requisitos

- Docker Desktop con Compose v2 (para n8n).
- Python 3.11 o posterior, fuera del contenedor.
- Git, para clonar el repositorio.
- Clave de Gemini API (capa gratuita). `preparar.py` la pide y la guarda cifrada
  en n8n; no se escribe en el repositorio.

## Puesta en marcha

### 1. Clonar y preparar (recomendado)

Con Docker Desktop abierto y Python 3.11 o posterior instalado:

```text
git clone https://github.com/abigailrey/Proyecto-final-.git
cd Proyecto-final-
python preparar.py
```

`preparar.py` hace todo lo que no requiere decisiones:

1. Comprueba Docker y levanta n8n con `docker compose up -d --wait`.
2. Crea `config.json` a partir del ejemplo, apuntando al Webhook.
3. Pide la clave de Gemini sin mostrarla en pantalla y la guarda cifrada como
   credencial de n8n (no se escribe en el repositorio).
4. Importa `workflow.json`, lo activa y espera a que la URL de producción
   responda.
5. Con `--probar`, envía una consulta real para confirmar que Gemini responde.

La primera vez n8n pide crear la **cuenta local** (es distinta de la de Google).
El script se detiene ahí: se crea en <http://localhost:5678> y se vuelve a
ejecutar. En la segunda ejecución queda todo listo.

```text
python preparar.py --probar
```

### 2. Alternativa manual

Si se prefiere hacerlo a mano:

```text
docker compose up -d --wait
docker compose ps
```

1. Abrir <http://localhost:5678>, crear la cuenta local y agregar una credencial
   de **Google Gemini** con la clave personal.
2. En n8n: **Workflows → Create Workflow → ⋯ → Import from File** y elegir
   `workflow.json`.
3. Abrir el nodo **Gemini**, seleccionar la credencial y guardar.
4. Activar el workflow con el interruptor **Active**.
5. Copiar la configuración:

```text
copy config.example.json config.json
```

La URL de producción es `http://127.0.0.1:5678/webhook/consultas`. Sin el
workflow activo esa URL responde 404; la URL `/webhook-test/...` solo funciona
mientras se usa el botón de prueba del editor.

El prompt editable está en `tools/prompt.txt` y se embebe en el JSON con
`python tools/build_workflow.py`; después de regenerar hay que volver a importar
`workflow.json`.

`config.json` (ignorado por git) debe apuntar a la URL de producción:

```json
{
  "webhook_url": "http://127.0.0.1:5678/webhook/consultas",
  "inbox_dir": "inbox",
  "state_file": "data/state.json"
}
```

Las rutas relativas se resuelven respecto del directorio del archivo de
configuración.

### 3. Ejecución

```text
python processor.py
```

Salida esperada por consulta:

```text
[consulta_006] resolved · institucion · fuentes: institucion
    La atención administrativa se realiza por correo electrónico…
```

Cada ejecución guarda `data/state.json`. Volver a ejecutar con el mismo inbox no
reenvía las consultas finalizadas; los `error` se reintentan una vez por corrida.

### 4. Bot por terminal

Para conversar con el bot, sin crear archivos:

```text
python bot.py
```

Ejemplo de sesión:

```text
Bot del Centro Horizonte
Respondo con la documentación institucional. Escribí 'salir' para terminar.

Vos: ¿Cuánto dura Programación Inicial?
Bot:
Programación Inicial dura ocho semanas, se dicta en modalidad virtual en directo
y no requiere conocimientos previos.

Fuentes: cursos

Vos: ¿Hay becas?
Bot:
No tengo información suficiente en la documentación para responder.
Derivo tu consulta al área humana.
Motivo: La documentación no incluye información sobre becas o descuentos.
Fuentes consultadas: cursos, inscripciones

Vos: salir
Hasta luego.
```

También se puede hacer una sola pregunta:

```text
python bot.py --once "¿Qué cursos ofrece el Centro Horizonte?"
```

El bot no guarda credenciales. Las conversaciones se registran en
`data/terminal_log.jsonl` (ignorado por git) para poder revisarlas; se puede
desactivar con `--sin-registro`. Si el servicio falla, el bot avisa y no inventa
una respuesta.

## Resultados de la integración

El 2/12 se ejecutó la integración completa contra n8n y Gemini.

**Doce consultas del starter:**

- **8 resueltas** (`consulta_001` a `008`) y **4 derivadas** (`009` a `012`),
  sin errores, que coincide con lo esperado antes de ejecutar.
- La segunda corrida omitió las doce consultas y no hizo solicitudes nuevas.

**Quince casos propios (`013` a `027`):**

- **8 resueltos** y **7 derivados**, según lo esperado.
- Cubren las siete categorías, consultas ambiguas, falta de información, temas
  fuera de alcance, requisitos, constancias y horarios.
- `consulta_021` («¿Se puede pagar en cuotas?») fue el caso que obligó a una
  nueva mejora del prompt: primero daba `resolved` y ahora deriva correctamente.

**Estado final:** 27 consultas procesadas (12 públicas + 15 propias), 16
`resolved` y 11 `needs_review`, sin errores. Las evidencias están en
`docs/evidencias/`.

Durante la integración aparecieron tres fallos técnicos reales (opción no
admitida por el modelo, cuerpo del Webhook como texto y límite de cuota). Están
documentados con su solución en [`docs/pruebas.md`](docs/pruebas.md), sección C.
El prompt se corrigió en cuatro iteraciones; el antes/después, incluida una
regresión detectada y corregida, está en la comparación de `docs/pruebas.md`.

## Pruebas

- Registro completo con resultados reales: [`docs/pruebas.md`](docs/pruebas.md).
- Pruebas automáticas del procesador y del bot (sin Docker ni Gemini):

```text
python -m unittest discover -s tests -p "test_*.py"
```

Son **23 pruebas**: contrato, estado, inbox, reintento, errores del Webhook y
formato del bot.

- Prueba rápida del workflow publicado:

```text
python tests/probar_webhook.py
```

- Pruebas técnicas sin Docker ni Gemini, contra un Webhook falso:

```text
python tests/mock_webhook.py --port 18765 --mode ok
python processor.py --config config_prueba.json
```

`config_prueba.json` apunta al mock y guarda su estado en
`data/state_prueba.json`, para no mezclarlo con la integración real. Borrar ese
archivo antes de repetir una prueba desde cero.

Modos del mock: `ok`, `needs_review`, `invalid_contract`, `invalid_json`,
`http_500`. Los fixtures están en `tests/fixtures/`.

Casos propios: `inbox_extra/consulta_013..027.txt` (se copian a `inbox/` para
probarlos). La tabla de esperados está en `inbox_extra/README.md` y los
resultados en `docs/pruebas.md`, sección E.

## Estructura

```text
preparar.py             alta automática: n8n, config, credencial y workflow
processor.py            procesador por lotes
bot.py                  bot interactivo por terminal
http_client.py          transporte HTTP provisto por el starter
config.example.json     configuración de ejemplo, sin secretos
compose.yaml            n8n 2.46.5 con la documentación montada en solo lectura
workflow.json           workflow exportado con el prompt embebido
knowledge/              base documental institucional
inbox/                  doce consultas del starter
inbox_extra/            quince casos propios de prueba
tests/                  webhook falso, fixtures, pruebas automáticas y del workflow
tools/                  prompt editable y generador del workflow
docs/                   diseño, bitácora, pruebas, guía de uso y evidencias
presentacion/           guion de la demostración
```

## Limitaciones conocidas

- El prototipo no vigila la carpeta: se ejecuta manualmente.
- No hay interfaz gráfica, base de datos, correo ni despliegue público.
- La capa gratuita de Gemini permite **15 solicitudes por minuto**. Una corrida
  de doce entra, pero quince seguidas agotan la cuota y dejan consultas en
  `error`, que se reintentan en la corrida siguiente.
- Las respuestas dependen de la calidad del prompt y del modelo; el contenido se
  evalúa en `docs/pruebas.md`, no solo el contrato.
- Un archivo de consulta vacío permanece en `error` y se reintenta en cada
  corrida hasta retirarlo del inbox.

## Documentación

- [Guía de uso para el equipo](docs/guia-uso.md)
- [Diseño](docs/diseno.md)
- [Bitácora](docs/bitacora.md)
- [Pruebas](docs/pruebas.md)
- [Revisión del equipo](docs/revision-equipo.md)
- [Presentación](presentacion/README.md)
- [Especificación técnica del starter](especificacion_tecnica.md)
