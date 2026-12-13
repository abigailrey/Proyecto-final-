# Sistema inteligente de gestión de consultas — Centro Horizonte

Prototipo local que responde consultas administrativas del Centro Horizonte
(institución ficticia) usando **Python + n8n + Gemini**. Responde solo con la
documentación institucional o deriva a revisión humana, y conserva el estado
entre ejecuciones. Se usa como bot por terminal o como procesador por lotes.

## Equipo

Abigail Rey, Alejo Fernández y Estela Barreto. Los tres participamos en todas las
etapas: diseño, código, workflow, prompt, pruebas, documentación y revisión. Las
responsabilidades fueron rotando; no hubo partes cerradas.

## Puesta en marcha

Requisitos: Docker Desktop con Compose v2, Python 3.11 o posterior y una clave
gratuita de Gemini.

```text
git clone https://github.com/abigailrey/Proyecto-final-.git
cd Proyecto-final-
python preparar.py
```

`preparar.py` levanta n8n, crea `config.json`, guarda la clave cifrada en n8n,
importa el workflow y lo activa. La primera vez se detiene para crear la cuenta
local de n8n (es distinta de la de Google); se crea en <http://localhost:5678> y
se vuelve a ejecutar.

Para comprobar todo con una consulta real:

```text
python preparar.py --probar
```

Si se prefiere hacerlo a mano, o si algo falla, está el paso a paso en
[`docs/guia-uso.md`](docs/guia-uso.md).

## Cómo funciona

```text
bot.py (terminal) ─┐
                   ├→ Webhook n8n → Gemini → JSON → validación → respuesta
inbox/*.txt → processor.py ─┘                              └→ data/state.json
```

1. `bot.py` o `processor.py` envían `{"id", "question"}` al Webhook con
   `call_n8n` (`http_client.py`).
2. n8n lee `/files/knowledge/knowledge_base.md`, arma el prompt, llama a Gemini y
   normaliza la respuesta a los seis campos del contrato.
3. Python valida el contrato, muestra el resultado y, en modo lote, guarda el
   estado de forma atómica. Las consultas `resolved` y `needs_review` no se
   reenvían; las que quedaron en `error` se reintentan una vez por corrida.

El contrato completo, las siete categorías, las cinco fuentes y la política de
estados están en [`especificacion_tecnica.md`](especificacion_tecnica.md) y en
[`docs/diseno.md`](docs/diseno.md).

## Uso

```text
python bot.py
python bot.py --once "¿Qué cursos ofrece el Centro Horizonte?"
python processor.py
```

El bot muestra la respuesta con sus fuentes o el aviso de derivación al área
humana. El procesador lee los `.txt` de `inbox/` y guarda el estado en
`data/state.json`. Para probar un caso propio:

```text
copy inbox_extra\consulta_016.txt inbox\
python processor.py
```

## Resultados

- **12 consultas del starter:** 8 `resolved` y 4 `needs_review`.
- **15 casos propios:** 8 `resolved` y 7 `needs_review`.
- **Total:** 27 consultas, 16 `resolved`, 11 `needs_review`, 0 errores.
- **23 pruebas automáticas** del procesador y del bot, todas OK.

Las respuestas se contrastaron con la base documental y las evidencias están en
[`docs/evidencias/`](docs/evidencias/). El detalle, incluida la comparación
antes/después del prompt y la regresión corregida, está en
[`docs/pruebas.md`](docs/pruebas.md).

## Pruebas

```text
python -m unittest discover -s tests -p "test_*.py"
python tests/probar_webhook.py
```

La primera corre las 23 pruebas sin Docker ni Gemini. La segunda envía una
consulta al workflow publicado y verifica el contrato. Para probar los caminos
de error sin red:

```text
python tests/mock_webhook.py --port 18765 --mode http_500
python processor.py --config config_prueba.json
```

## Documentación

| Documento | Contenido |
|---|---|
| [`docs/diseno.md`](docs/diseno.md) | Problema, alcance, recorrido y decisiones |
| [`docs/bitacora.md`](docs/bitacora.md) | Sesiones, errores, verificaciones y uso de IA |
| [`docs/pruebas.md`](docs/pruebas.md) | Casos, resultados, incidencias y comparación |
| [`docs/guia-uso.md`](docs/guia-uso.md) | Instalación, uso y problemas frecuentes |
| [`docs/revision-equipo.md`](docs/revision-equipo.md) | Revisión y firma antes de la entrega |
| [`presentacion/README.md`](presentacion/README.md) | Guion de la demostración |
| [`presentacion/diapositivas.html`](presentacion/diapositivas.html) | Diapositivas para proyectar (6 pantallas) |
| [`presentacion/diapositivas.pdf`](presentacion/diapositivas.pdf) | Las mismas diapositivas en PDF (6 páginas) |

## Seguridad y uso de IA

- Solo datos sintéticos; no se procesó información real.
- La clave de Gemini se pide sin mostrarla y queda cifrada en n8n. `config.json`,
  `data/` y `.env` están fuera de git; no hay claves en el repositorio, el prompt
  ni las capturas.
- n8n corre local y la documentación se monta en solo lectura.
- El código y la documentación se desarrollaron con **DeepSeek y OpenCode**, por
  capacidad y facilidad para iterar y revisar. La IA propuso y redactó; el equipo
  decidió, ejecutó y verificó cada cambio. La bitácora fue reescrita con IA para
  que tuviera un formato profesional, legible y claro.
- Los detalles de seguridad, ética y gobernanza están en
  [`docs/bitacora.md`](docs/bitacora.md), sección 3.

## Limitaciones

- El prototipo se ejecuta manualmente: no vigila la carpeta.
- Sin interfaz gráfica, base de datos, correo ni despliegue público.
- La capa gratuita de Gemini permite 15 solicitudes por minuto; una corrida de 12
  entra, pero 15 seguidas agotan la cuota y dejan `error` reintentables.
- Una consulta vacía permanece en `error` hasta retirarla del inbox.
