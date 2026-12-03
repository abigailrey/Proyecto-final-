# Guía de uso para el equipo

Esta guía explica cómo levantar el sistema y usarlo desde la terminal, sin tocar
código. Está pensada para que cualquier integrante pueda probarlo y explicarlo.

## 1. Qué necesitan

- Docker Desktop abierto y funcionando.
- Python 3.11 o posterior.
- Git, para clonar el repositorio.
- Una clave personal de Gemini (capa gratuita), que se pide una sola vez.
- Conexión a internet para la primera ejecución (Gemini).

## 2. Instalar desde cero (una sola vez)

```text
git clone https://github.com/abigailrey/Proyecto-final-.git
cd Proyecto-final-
python preparar.py
```

El script levanta n8n, crea `config.json`, guarda la credencial de Gemini,
importa el workflow y lo activa. La primera vez se detiene para que creen la
**cuenta local de n8n** (es distinta de la de Google):

1. Abrir <http://localhost:5678>.
2. Completar el formulario de la primera vez y guardar el correo y la
   contraseña.
3. Volver a ejecutar `python preparar.py`.

En esa segunda ejecución pide la clave de Gemini sin mostrarla en pantalla y
termina con:

```text
Todo listo.
  Credencial de Gemini configurada y workflow activo.
```

Para comprobar de punta a punta, con una consulta real:

```text
python preparar.py --probar
```

La clave no se escribe en el repositorio: queda cifrada dentro de n8n. Si alguna
vez hay que volver a ejecutar el script, no rompe nada: conserva `config.json` y
actualiza el mismo workflow. Para no volver a pegar la clave, se puede usar:

```text
python preparar.py --sin-clave
```

### Si algo no se puede automatizar

El script no pudo importar la credencial (por ejemplo, porque se usó
`--sin-clave`), o se prefiere hacerlo a mano:

1. Abrir <http://localhost:5678>.
2. **Workflows → Create Workflow → ⋯ → Import from File** y elegir
   `workflow.json`.
3. Abrir el nodo **Gemini** y elegir la credencial
   **Google Gemini(PaLM) Api account** o crear una nueva con la clave.
4. Guardar y activar el workflow con el interruptor **Active**.

La URL de producción es `http://127.0.0.1:5678/webhook/consultas`. Si el workflow
no está activo, esa URL devuelve 404.

### Volver a levantar n8n en otra sesión

La instalación queda guardada. Alcanza con:

```text
docker compose up -d --wait
docker compose ps
```

Tiene que aparecer el contenedor `centro-horizonte-n8n-1` como `healthy`.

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

Cada integrante puede usar esta secuencia:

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
| `preparar.py` dice «Docker no está iniciado» | Docker Desktop cerrado | Abrirlo, esperar «Running» y reintentar |
| `preparar.py` se detiene para crear la cuenta | Es la primera vez | Crear la cuenta en <http://localhost:5678> y volver a ejecutar |
| `HTTP 404` | Workflow inactivo | Ejecutar `python preparar.py` o activarlo en n8n |
| `HTTP 500` + «model not found» | El modelo no está disponible en la cuenta | Revisar el modelo en el nodo Gemini |
| `HTTP 500` + `429` o «quota» | Límite de 15 solicitudes por minuto | Esperar 65 s y reintentar |
| «Credential not set» | Falta seleccionar la credencial | Abrir el nodo Gemini y guardar la credencial |
| `No se encontró config.json` | Falta la configuración | `python preparar.py` o `copy config.example.json config.json` |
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

- [ ] Clonaron el repositorio y `python preparar.py` terminó con «Todo listo».
- [ ] n8n está `healthy` y el workflow está activo.
- [ ] `python bot.py` responde una consulta con fuentes.
- [ ] `python bot.py` deriva una consulta sin información.
- [ ] `python processor.py` omite las consultas ya finalizadas.
- [ ] Las 23 pruebas pasan.
- [ ] Saben explicar por qué `horarios` es categoría pero no fuente.
- [ ] Saben explicar por qué un fallo técnico queda en `error`.
