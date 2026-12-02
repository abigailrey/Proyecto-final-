# Evidencias de la integración

Estados reales producidos por `processor.py` contra n8n + Gemini el 2026-12-02.
Son archivos de solo lectura para la defensa; el estado activo es
`data/state.json` y está ignorado por git.

| Archivo | Momento | Contenido |
|---|---|---|
| `estado_linea_base.json` | Primera corrida, antes de mejorar el prompt | 12 consultas: 9 `resolved` y 3 `needs_review` |
| `estado_final.json` | Después de las dos mejoras del prompt | 15 entradas: las 12 del starter (8 `resolved`, 4 `needs_review`) y las 3 propias (`013`–`015`, las tres `needs_review`) |

Cómo se generaron:

```text
rm -f data/state.json
python processor.py
copy data/state.json docs/evidencias/estado_final.json
```

La comparación y las conclusiones están en `docs/pruebas.md`, sección D y en la
sección «Comparación de una mejora». Las respuestas visibles en estos archivos
son sintéticas y provienen de la documentación ficticia del proyecto.
