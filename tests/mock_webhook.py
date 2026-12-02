#!/usr/bin/env python3
"""Webhook falso para probar el procesador sin Docker ni Gemini.

Simula el contrato de n8n para comprobar la validación y el manejo de errores
de ``processor.py``. No clasifica consultas ni usa un modelo: solo devuelve
respuestas canónicas o fallos controlados.

Uso:
    python tests/mock_webhook.py --port 8765 --mode ok

Modos:
    ok                 respuesta válida (resolved, fuente institucion)
    needs_review       respuesta válida derivada a revisión humana
    invalid_contract   respuesta que incumple el contrato (id y campos)
    invalid_json       cuerpo que no es JSON
    http_500           error HTTP 500
"""

from __future__ import annotations

import argparse
import json
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


class Manejador(BaseHTTPRequestHandler):
    modo = "ok"

    def do_POST(self) -> None:  # noqa: N802 (nombre exigido por http.server)
        largo = int(self.headers.get("Content-Length", 0))
        crudo = self.rfile.read(largo) if largo else b"{}"

        try:
            solicitud = json.loads(crudo.decode("utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError):
            solicitud = {}

        id_consulta = solicitud.get("id", "")
        pregunta = solicitud.get("question", "")
        print(f"[mock:{self.modo}] id={id_consulta!r} pregunta={pregunta[:60]!r}", flush=True)

        if self.modo == "http_500":
            self._responder(500, b'{"error": "fallo simulado"}', "application/json")
            return

        if self.modo == "invalid_json":
            self._responder(200, b"esto no es JSON", "text/plain; charset=utf-8")
            return

        if self.modo == "invalid_contract":
            cuerpo = {
                "id": "otro_id",
                "category": "horarios",
                "status": "resolved",
                "answer": "",
                "reason": "no debería estar",
                "sources": ["horarios", "cursos", "cursos"],
            }
        elif self.modo == "needs_review":
            cuerpo = {
                "id": id_consulta,
                "category": "cursos",
                "status": "needs_review",
                "answer": None,
                "reason": "Respuesta simulada: la consulta requiere revisión humana.",
                "sources": ["cursos"],
            }
        else:
            cuerpo = {
                "id": id_consulta,
                "category": "institucion",
                "status": "resolved",
                "answer": f"Respuesta simulada para {id_consulta}.",
                "reason": None,
                "sources": ["institucion"],
            }

        self._responder(
            200,
            json.dumps(cuerpo, ensure_ascii=False).encode("utf-8"),
            "application/json; charset=utf-8",
        )

    def _responder(self, codigo: int, cuerpo: bytes, tipo: str) -> None:
        self.send_response(codigo)
        self.send_header("Content-Type", tipo)
        self.send_header("Content-Length", str(len(cuerpo)))
        self.end_headers()
        self.wfile.write(cuerpo)

    def log_message(self, formato: str, *args: object) -> None:
        """Silencia el log por defecto; ya imprimimos cada solicitud."""


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    parser = argparse.ArgumentParser(description="Webhook falso para pruebas locales.")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument(
        "--mode",
        default="ok",
        choices=["ok", "needs_review", "invalid_contract", "invalid_json", "http_500"],
    )
    args = parser.parse_args()

    Manejador.modo = args.mode
    servidor = ThreadingHTTPServer(("127.0.0.1", args.port), Manejador)
    print(f"Mock escuchando en http://127.0.0.1:{args.port}/webhook/consultas (modo {args.mode})")
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        print("Mock detenido.")
    finally:
        servidor.server_close()


if __name__ == "__main__":
    main()
