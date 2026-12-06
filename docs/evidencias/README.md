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
| `pruebas_automaticas.txt` | 2026-12-02 | Salida de `unittest`: 23 pruebas del procesador y del bot, todas OK |
| `corrida_casos_extra.txt` | 2026-12-02, primera corrida de los 15 casos propios | Resultados de `013` a `027`; `021` quedó mal como `resolved` |
| `corrida_casos_extra_prompt_v4.txt` | 2026-12-02, primer intento de corrección | `021` pasó a `needs_review`, pero `005` también se derivó por error (regresión) |
| `corrida_casos_extra_prompt_v5.txt` | 2026-12-02, después de corregir el prompt | Repetición del conjunto público y de `021`; `005` volvió a `resolved` y `021` a `needs_review` |
| `estado_casos_extra_linea_base.json` | Antes de la mejora del prompt v4 | 27 entradas: 17 `resolved` y 10 `needs_review` (con `021` mal) |
| `estado_casos_extra_final.json` | Después del prompt v5 | 27 entradas: 16 `resolved` y 11 `needs_review` |
| `bot_prompt_v5.txt` | 2026-12-02, bot contra n8n real | Una consulta resuelta con fuentes y una derivada con el aviso al área humana |
| `bot_interactivo.txt` | 2026-12-02, modo conversación | Pregunta escrita por entrada estándar, respuesta con fuentes y salida con `salir` |
| `alta_automatica.txt` | 2026-12-02, clon limpio con proyecto Docker aparte | Primera ejecución, alta con clave, reejecución sin clave, bot y pruebas: `preparar.py` deja todo funcionando |
| `prueba_pc_abigail_2026-12-06.txt` | 2026-12-06, PC de Abigail | Transcripción de la captura: alta, bot (resuelta, derivada y comandos fuera de alcance), 23 pruebas y procesador con la `007` en `error` HTTP 500 |

Cómo se generaron:

```text
rm -f data/state.json
python processor.py
copy data/state.json docs/evidencias/estado_final.json
```

La comparación y las conclusiones están en `docs/pruebas.md`, sección D y en la
sección «Comparación de una mejora». Las respuestas visibles en estos archivos
son sintéticas y provienen de la documentación ficticia del proyecto.
