# Revisión del equipo antes de la entrega

Este documento se completa **después** de que cada integrante revise los
artefactos. No reemplaza la bitácora: las observaciones y correcciones se anotan
también en `docs/bitacora.md`, con fecha.

Regla de la defensa: cualquier integrante debe poder explicar cualquier
artefacto, no solo el propio.

## 1. Revisión por rol

### Abigail Rey — coordinación, repositorio y documentación

- [ ] Leer `README.md` completo y comprobar que los comandos funcionan.
- [ ] Revisar `docs/diseno.md`: problema, límites, responsabilidades y las diez
      decisiones.
- [ ] Revisar `docs/bitacora.md`: fechas, participantes, dificultades,
      correcciones y uso de IA.
- [ ] Revisar `docs/pruebas.md` contra `docs/evidencias/`: que cada número
      coincida con el archivo citado.
- [ ] Comprobar que el repositorio no tenga claves, `config.json` ni
      `data/state.json`.
- [ ] Verificar que el repositorio sea público y que la rama `main` esté al día.

### Alejo Fernández — Python y entorno

- [ ] Clonar el repositorio en una carpeta vacía y seguir el README desde cero.
- [ ] Ejecutar `python preparar.py` desde el clon y comprobar que deja el
      workflow activo; repetirlo sin clave y verificar que no pierde la
      credencial.
- [ ] Ejecutar `python -m py_compile preparar.py processor.py bot.py http_client.py`.
- [ ] Ejecutar `python -m unittest discover -s tests -p "test_*.py"`: 23 OK.
- [ ] Ejecutar el mock en modo `ok` y comprobar 12 resueltas; repetir y comprobar
      12 omitidas.
- [ ] Probar el estado corrupto: debe salir con código 2 y no modificar el
      archivo.
- [ ] Probar una consulta vacía: debe quedar en `error` sin llamar a n8n.
- [ ] Explicar `validar_respuesta`, `guardar_estado` y el reintento de `error`.
- [ ] Probar `bot.py` con una consulta resuelta y una derivada; explicar cómo
      muestra las fuentes y el aviso al área humana.

### Estela Barreto — n8n, prompt y Gemini

- [ ] Importar `workflow.json` en un n8n limpio y seleccionar la credencial.
      Puede hacerse con `python preparar.py` o a mano desde el editor.
- [ ] Revisar `tools/prompt.txt`: política, límites y esquema de seis campos.
- [ ] Ejecutar una consulta resuelta y una derivada; comparar con la
      documentación.
- [ ] Revisar los 15 casos propios y la mejora de `consulta_021`.
- [ ] Explicar por qué `horarios` es categoría pero no fuente.
- [ ] Explicar qué pasa si Gemini falla y por qué no se marca `needs_review`.
- [ ] Verificar que el workflow activo responda en `/webhook/consultas`.

## 2. Revisión cruzada

Cada integrante revisa el artefacto principal de otra persona y deja una
observación concreta (no solo «está bien»).

| Revisor | Revisa | Fecha | Observación o corrección |
|---|---|---|---|
| Abigail Rey | `processor.py` y pruebas | | |
| Alejo Fernández | `workflow.json` y prompt | | |
| Estela Barreto | README y diseño | | |

## 3. Ensayo de la demostración

- [ ] Ensayo 1 cronometrado: 10–12 minutos, sin leer todo el guion.
- [ ] Ensayo 2 con preguntas del resto del equipo.
- [ ] Probar la demo de fallo con el mock, sin depender de internet.
- [ ] Grabar un video de respaldo de la demo completa.
- [ ] Confirmar que cada bloque tiene expositor y que todos pueden responder
      preguntas de cualquier bloque.

## 4. Cierre

- [ ] Revisar la lista de entrega de `docs/plan-de-trabajo.md`.
- [ ] Congelar el repositorio el 14/12.
- [ ] Etiquetar la entrega (`v1.0`) y verificar el clon limpio una última vez.
- [ ] Entregar el 15/12.

## Firma de revisión

| Integrante | Revisó | Fecha | Firma |
|---|---|---|---|
| Abigail Rey | | | |
| Alejo Fernández | | | |
| Estela Barreto | | | |
