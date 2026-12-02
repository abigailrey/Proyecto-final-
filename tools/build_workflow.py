#!/usr/bin/env python3
"""Genera workflow.json a partir del prompt de tools/prompt.txt.

El prompt queda embebido en el workflow: ese archivo es la fuente editable y
workflow.json el artefacto que se importa en n8n. Ejecutar desde la raíz:

    python tools/build_workflow.py
"""

from __future__ import annotations

import json
import uuid
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
PLANTILLA = (RAIZ / "tools" / "prompt.txt").read_text(encoding="utf-8")

ARMAR_PROMPT = """// Arma el contexto: documentación completa + consulta del Webhook.
const entradaWebhook = $('Webhook').first().json;
let cuerpo = entradaWebhook.body;
if (typeof cuerpo === 'string') {
  try { cuerpo = JSON.parse(cuerpo); } catch (e) { cuerpo = null; }
}
const solicitud = (cuerpo && typeof cuerpo === 'object') ? cuerpo : entradaWebhook;
const documento = $input.first().json.documento;
const plantilla = __PLANTILLA__;
const prompt = plantilla
  .replaceAll('{{DOCUMENTO}}', () => documento)
  .replaceAll('{{PREGUNTA}}', () => String(solicitud.question ?? ''));
return [{ json: { id: solicitud.id, question: solicitud.question, prompt } }];
"""

NORMALIZAR = """// Deja la respuesta del modelo en el contrato exacto de seis campos.
const entradaWebhook = $('Webhook').first().json;
let cuerpo = entradaWebhook.body;
if (typeof cuerpo === 'string') {
  try { cuerpo = JSON.parse(cuerpo); } catch (e) { cuerpo = null; }
}
const solicitud = (cuerpo && typeof cuerpo === 'object') ? cuerpo : entradaWebhook;
const entrada = $input.first().json;

function textoDeRespuesta(item) {
  if (item && typeof item.mergedResponse === 'string') return item.mergedResponse;
  const partes = item && item.content && item.content.parts;
  if (Array.isArray(partes)) {
    return partes.map((p) => (p && typeof p.text === 'string' ? p.text : '')).join('');
  }
  if (item && typeof item.text === 'string') return item.text;
  return '';
}

let texto = textoDeRespuesta(entrada).trim();
if (!texto) throw new Error('Gemini no devolvió texto utilizable.');
texto = texto.replace(/^```(?:json)?/i, '').replace(/```$/, '').trim();

let datos;
try {
  datos = JSON.parse(texto);
} catch (error) {
  throw new Error('Gemini no devolvió JSON válido: ' + texto.slice(0, 200));
}

if (!datos || typeof datos !== 'object' || Array.isArray(datos)) {
  throw new Error('La respuesta de Gemini no es un objeto JSON.');
}

const CATEGORIAS = ['institucion', 'cursos', 'inscripciones', 'horarios', 'calendario', 'certificaciones', 'fuera_de_alcance'];
const FUENTES = ['institucion', 'cursos', 'inscripciones', 'calendario', 'certificaciones'];

const categoria = typeof datos.category === 'string' ? datos.category : '';
if (!CATEGORIAS.includes(categoria)) {
  throw new Error('Categoría inválida: ' + JSON.stringify(datos.category));
}

const estado = datos.status;
if (estado !== 'resolved' && estado !== 'needs_review') {
  throw new Error('Estado inválido: ' + JSON.stringify(datos.status));
}

const fuentes = [...new Set(
  (Array.isArray(datos.sources) ? datos.sources : [])
    .filter((f) => typeof f === 'string' && FUENTES.includes(f)),
)];

const answer = estado === 'resolved' ? String(datos.answer == null ? '' : datos.answer).trim() : null;
const reason = estado === 'needs_review' ? String(datos.reason == null ? '' : datos.reason).trim() : null;

if (estado === 'resolved' && !answer) throw new Error('Estado resolved sin answer.');
if (estado === 'resolved' && fuentes.length === 0) throw new Error('Estado resolved sin fuentes válidas.');
if (estado === 'needs_review' && !reason) throw new Error('Estado needs_review sin reason.');

return [{
  json: {
    id: solicitud.id,
    category: categoria,
    status: estado,
    answer,
    reason,
    sources: fuentes,
  },
}];
"""


def nodo(nombre, tipo, version, posicion, parametros, **extra):
    datos = {
        "parameters": parametros,
        "id": str(uuid.uuid5(uuid.NAMESPACE_URL, f"centro-horizonte/{nombre}")),
        "name": nombre,
        "type": tipo,
        "typeVersion": version,
        "position": posicion,
    }
    datos.update(extra)
    return datos


def main() -> None:
    webhook = nodo(
        "Webhook",
        "n8n-nodes-base.webhook",
        2,
        [-460, 0],
        {
            "httpMethod": "POST",
            "path": "consultas",
            "responseMode": "responseNode",
            "options": {},
        },
        webhookId=str(uuid.uuid5(uuid.NAMESPACE_URL, "centro-horizonte/webhook/consultas")),
    )

    leer = nodo(
        "Leer conocimiento",
        "n8n-nodes-base.readWriteFile",
        1.1,
        [-240, 0],
        {
            "operation": "read",
            "fileSelector": "/files/knowledge/knowledge_base.md",
            "options": {},
        },
    )

    extraer = nodo(
        "Extraer texto",
        "n8n-nodes-base.extractFromFile",
        1.2,
        [-20, 0],
        {
            "operation": "text",
            "binaryPropertyName": "data",
            "destinationKey": "documento",
            "options": {},
        },
    )

    armar = nodo(
        "Armar prompt",
        "n8n-nodes-base.code",
        2,
        [200, 0],
        {"jsCode": ARMAR_PROMPT.replace("__PLANTILLA__", json.dumps(PLANTILLA, ensure_ascii=False))},
    )

    gemini = nodo(
        "Gemini",
        "@n8n/n8n-nodes-langchain.googleGemini",
        1.2,
        [420, 0],
        {
            "resource": "text",
            "operation": "message",
            "modelId": {
                "__rl": True,
                "mode": "list",
                "value": "models/gemini-3.5-flash-lite",
                "cachedResultName": "gemini-3.5-flash-lite",
            },
            "messages": {
                "values": [
                    {
                        "content": "={{ $json.prompt }}",
                        "role": "user",
                    }
                ]
            },
            "simplify": True,
            "jsonOutput": True,
            "options": {
                "systemMessage": (
                    "Respondés consultas administrativas usando solo la documentación "
                    "provista. Devolvés únicamente JSON válido, sin texto adicional."
                ),
                "temperature": 0,
                "maxOutputTokens": 2048,
                "includeMergedResponse": True,
            },
        },
    )

    normalizar = nodo(
        "Normalizar respuesta",
        "n8n-nodes-base.code",
        2,
        [640, 0],
        {"jsCode": NORMALIZAR},
    )

    responder = nodo(
        "Responder",
        "n8n-nodes-base.respondToWebhook",
        1,
        [860, 0],
        {"respondWith": "firstIncomingItem", "options": {}},
    )

    workflow = {
        "name": "Consultas Centro Horizonte",
        "nodes": [webhook, leer, extraer, armar, gemini, normalizar, responder],
        "connections": {
            "Webhook": {"main": [[{"node": "Leer conocimiento", "type": "main", "index": 0}]]},
            "Leer conocimiento": {"main": [[{"node": "Extraer texto", "type": "main", "index": 0}]]},
            "Extraer texto": {"main": [[{"node": "Armar prompt", "type": "main", "index": 0}]]},
            "Armar prompt": {"main": [[{"node": "Gemini", "type": "main", "index": 0}]]},
            "Gemini": {"main": [[{"node": "Normalizar respuesta", "type": "main", "index": 0}]]},
            "Normalizar respuesta": {"main": [[{"node": "Responder", "type": "main", "index": 0}]]},
        },
        "settings": {"executionOrder": "v1"},
        "pinData": {},
        "active": False,
    }

    destino = RAIZ / "workflow.json"
    destino.write_text(
        json.dumps(workflow, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(f"workflow.json generado ({destino.stat().st_size} bytes, {len(workflow['nodes'])} nodos)")


if __name__ == "__main__":
    main()
