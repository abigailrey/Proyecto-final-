# Evidencias de la integración

Estados reales producidos por `processor.py` contra n8n + Gemini el 2026-12-02.
Son archivos de solo lectura para la defensa; el estado activo es
`data/state.json` y está ignorado por git.

| Archivo | Momento | Contenido |
|---|---|---|
| `estado_linea_base.json` | Primera corrida, antes de mejorar el prompt | 12 consultas: 9 `resolved` y 3 `needs_review` |
| `estado_final.json` | Después de las dos mejoras del prompt | 15 entradas: las 12 del starter (8 `resolved`, 4 `needs_review`) y las 3 propias (`013`–`015`, las tres `needs_review`) |
| `verificacion_entorno.txt` | 2026-12-02, con n8n en marcha | Versiones de Docker, Compose y n8n, estado del contenedor, healthcheck y prueba de que el montaje es de solo lectura |
| `prueba_webhook_evidencia_006.txt` | 2026-12-02, workflow publicado | Respuesta real del Webhook para una consulta administrativa y confirmación del contrato |
| `corrida_sin_reenvio.txt` | 2026-12-02, después de la integración | Segunda corrida sobre las 12 consultas finalizadas: 0 solicitudes y 12 omitidas |
| `pruebas_automaticas.txt` | 2026-12-02 | Salida de `unittest`: 15 pruebas del procesador, todas OK |

Cómo se generaron:

```text
rm -f data/state.json
python processor.py
copy data/state.json docs/evidencias/estado_final.json
```

La comparación y las conclusiones están en `docs/pruebas.md`, sección D y en la
sección «Comparación de una mejora». Las respuestas visibles en estos archivos
son sintéticas y provienen de la documentación ficticia del proyecto.
