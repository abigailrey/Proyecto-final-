# Guía de uso para el equipo

Esta guía explica cómo levantar el sistema y usarlo desde la terminal, sin tocar
código. Está pensada para que Abigail y Estela puedan probarlo y explicarlo.

## 1. Qué necesitan

- Docker Desktop abierto y funcionando.
- Python 3.11 o posterior.
- El repositorio clonado y una credencial de Gemini creada en n8n.
- Conexión a internet para la primera ejecución (Gemini).

## 2. Levantar n8n (una vez por sesión)

Desde la carpeta del proyecto:

```text
docker compose up -d --wait
docker compose ps
```

Tiene que aparecer el contenedor `centro-horizonte-n8n-1` como `healthy`.
Después abrir <http://localhost:5678>.

### Importar el workflow

1. **Workflows → Create Workflow → ⋯ → Import from File**.
2. Elegir `workflow.json`.
3. Abrir el nodo **Gemini** y seleccionar la credencial
   **Google Gemini(PaLM) Api account**.
4. Guardar y activar el workflow con el interruptor **Active**.

La URL de producción es `http://127.0.0.1:5678/webhook/consultas`. Si el workflow
no está activo, esa URL devuelve 404.

### Configurar Python

```text
copy config.example.json config.json
```

`config.json` ya viene apuntando a la URL de producción. No se sube al
repositorio porque puede contener datos locales.

## 3. Usar el bot por terminal

Comando:

```text
python bot.py
```

Van a ver:

```text
Bot del Centro Horizonte
Respondo con la documentación institucional. Escribí 'salir' para terminar.

Vos:
```

Escriben una consulta y presionan Enter. Ejemplos para probar:

```text
¿Qué cursos ofrece el Centro Horizonte?
¿Cuánto dura Programación Inicial?
¿Puedo inscribirme si tengo 15 años?
¿Hay becas o descuentos?
¿Me ayudan con la visa de estudiante?
```

Qué significa cada salida:

| Salida | Significado |
|---|---|
| Texto de respuesta + `Fuentes: cursos` | La documentación alcanzó; la respuesta está respaldada |
| «No tengo información suficiente… Derivo tu consulta al área humana» | El bot no inventa: la consulta va a revisión humana |
| «No pude comunicarme con el servicio…» | Fallo técnico de n8n o Gemini; probar de nuevo en unos segundos |
| «El servicio devolvió una respuesta que no cumple el contrato» | El workflow devolvió algo inválido; revisar n8n |

Para salir: escribir `salir`, `exit` o `quit`, o presionar `Ctrl+C`.

Para una sola pregunta, sin entrar al modo conversación:

```text
python bot.py --once "¿Qué cursos ofrece el Centro Horizonte?"
```

Las conversaciones se guardan en `data/terminal_log.jsonl` para revisarlas. Ese
archivo no se sube a git. Se puede desactivar con `--sin-registro`.

## 4. Usar el procesador por lotes

El procesador lee archivos de `inbox/`, no pregunta por terminal.

```text
python processor.py
```

- La primera vez procesa las consultas pendientes.
- Si se vuelve a ejecutar, omite las que ya están `resolved` o `needs_review`.
- Las que quedaron en `error` se reintentan una vez por corrida.
- El estado queda en `data/state.json`.

Para probar un caso propio:

```text
copy inbox_extra\consulta_016.txt inbox\
python processor.py
```

Después se puede borrar el archivo de `inbox/`; el resultado queda en el estado.

## 5. Verificar que todo funciona

```text
python -m unittest discover -s tests -p "test_*.py"
```

Tienen que pasar **23 pruebas**. Si alguna falla, no sigan con la demo: avisen y
revisen el error.

Para probar el workflow sin abrir el editor:

```text
python tests/probar_webhook.py
```

Debe mostrar los seis campos y «El contrato se cumple».

## 6. Qué explicar en la defensa

Cada una puede usar esta secuencia:

1. **Entrada:** el bot o el procesador leen una consulta y envían
   `{"id", "question"}` al Webhook.
2. **n8n:** lee `knowledge_base.md`, arma el prompt y llama a Gemini.
3. **Gemini:** responde solo con la documentación, en un JSON de seis campos.
4. **Python:** valida el contrato, muestra la respuesta y guarda el estado.
5. **Derivación:** si falta información, es ambiguo o está fuera de alcance, el
   estado es `needs_review` y el bot avisa que deriva al área humana.
6. **Error técnico:** si n8n o Gemini fallan, queda `error`, no
   `needs_review`, y se reintenta en la próxima corrida.

## 7. Problemas frecuentes

| Síntoma | Causa probable | Solución |
|---|---|---|
| `HTTP 404` | Workflow inactivo | Activarlo en n8n |
| `HTTP 500` + «model not found» | El modelo no está disponible en la cuenta | Revisar el modelo en el nodo Gemini |
| `HTTP 500` + `429` o «quota» | Límite de 15 solicitudes por minuto | Esperar 65 s y reintentar |
| «Credential not set» | Falta seleccionar la credencial | Abrir el nodo Gemini y guardar la credencial |
| `No se encontró config.json` | Falta copiar la configuración | `copy config.example.json config.json` |
| El bot no responde | n8n está apagado | `docker compose up -d --wait` |

## 8. Reglas para no romper la entrega

- No subir `config.json`, claves ni `data/state.json`.
- No editar `data/state.json` a mano.
- No cambiar el contenido de una consulta ya finalizada con el mismo ID; crear
  un archivo nuevo.
- No ejecutar más de 12 consultas seguidas sin esperar: la capa gratuita permite
  15 por minuto.
- Antes de la entrega, ejecutar las 23 pruebas y probar el bot con una consulta
  resuelta y una derivada.

## 9. Checklist para mostrar el sistema

- [ ] n8n está `healthy` y el workflow está activo.
- [ ] `python bot.py` responde una consulta con fuentes.
- [ ] `python bot.py` deriva una consulta sin información.
- [ ] `python processor.py` omite las consultas ya finalizadas.
- [ ] Las 23 pruebas pasan.
- [ ] Saben explicar por qué `horarios` es categoría pero no fuente.
- [ ] Saben explicar por qué un fallo técnico queda en `error`.
