#!/usr/bin/env python3
"""Envía una consulta de prueba al Webhook de n8n y revisa el contrato.

Sirve para comprobar el workflow publicado antes de ejecutar todo el inbox y
para la demostración.

Uso:
    python tests/probar_webhook.py
    python tests/probar_webhook.py --question "¿Cuánto dura el curso?" --id prueba_002
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from http_client import WebhookError, call_n8n  # noqa: E402
from processor import validar_respuesta  # noqa: E402

URL_POR_DEFECTO = "http://127.0.0.1:5678/webhook/consultas"
PREGUNTA_POR_DEFECTO = "¿Cómo puedo contactar al área administrativa?"


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    parser = argparse.ArgumentParser(description="Prueba una consulta contra el Webhook de n8n.")
    parser.add_argument("--url", default=URL_POR_DEFECTO)
    parser.add_argument("--id", default="prueba_001")
    parser.add_argument("--question", default=PREGUNTA_POR_DEFECTO)
    args = parser.parse_args()

    print(f"POST {args.url}")
    print(f"Consulta ({args.id}): {args.question}")

    try:
        respuesta = call_n8n(args.url, {"id": args.id, "question": args.question})
    except WebhookError as exc:
        print(f"\nERROR: {exc}")
        return 1

    print("\nRespuesta:")
    print(json.dumps(respuesta, ensure_ascii=False, indent=2))

    problemas = validar_respuesta(respuesta, args.id)
    if problemas:
        print("\nEl contrato NO se cumple:")
        for problema in problemas:
            print(f"  - {problema}")
        return 1

    print("\nEl contrato se cumple.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
