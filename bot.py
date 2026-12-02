#!/usr/bin/env python3
"""Bot de terminal del Centro Horizonte.

Escribe una consulta, se envía al workflow de n8n y la respuesta se muestra en
la misma terminal. Si la documentación no alcanza, el bot avisa que deriva la
consulta al área humana.

Uso:
    python bot.py
    python bot.py --config config.json
    python bot.py --once "¿Qué cursos ofrece el Centro Horizonte?"

Solo usa la biblioteca estándar. El transporte HTTP es ``call_n8n``.
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from http_client import WebhookError, call_n8n
from processor import ErrorDeConfiguracion, cargar_configuracion, validar_respuesta

SALIR = {"salir", "exit", "quit", "q"}
LOG_POR_DEFECTO = "terminal_log.jsonl"


def nuevo_id() -> str:
    """Identificador único para una consulta escrita en la terminal."""
    return "terminal_" + datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S_%f")


def texto_de_derivacion(respuesta: dict[str, Any]) -> str:
    """Mensaje claro cuando la consulta necesita una persona."""
    fuentes = ", ".join(respuesta["sources"]) or "ninguna"
    return (
        "No tengo información suficiente en la documentación para responder.\n"
        "Derivo tu consulta al área humana.\n"
        f"Motivo: {respuesta['reason']}\n"
        f"Fuentes consultadas: {fuentes}"
    )


def formatear_respuesta(respuesta: dict[str, Any]) -> str:
    """Devuelve el texto que se muestra en la terminal."""
    if respuesta["status"] == "resolved":
        fuentes = ", ".join(respuesta["sources"]) or "ninguna"
        return f"{respuesta['answer']}\n\nFuentes: {fuentes}"
    return texto_de_derivacion(respuesta)


def registrar(ruta: Path, datos: dict[str, Any]) -> None:
    """Agrega una línea al registro local de la terminal (no se versiona)."""
    try:
        ruta.parent.mkdir(parents=True, exist_ok=True)
        with ruta.open("a", encoding="utf-8", newline="\n") as archivo:
            archivo.write(json.dumps(datos, ensure_ascii=False) + "\n")
    except OSError:
        # El registro es una ayuda, no debe interrumpir la conversación.
        pass


def responder(
    pregunta: str,
    config: dict[str, Any],
    log_path: Path | None = None,
) -> int:
    """Envía una pregunta, muestra la respuesta y devuelve un código de salida."""
    pregunta = pregunta.strip()
    if not pregunta:
        print("Escribí una consulta antes de enviar.")
        return 2

    id_consulta = nuevo_id()
    try:
        respuesta = call_n8n(
            config["webhook_url"],
            {"id": id_consulta, "question": pregunta},
        )
    except WebhookError as exc:
        print(
            "No pude comunicarme con el servicio de consultas.\n"
            f"Detalle: {exc}\n"
            "La consulta no se respondió. Probá de nuevo en unos segundos."
        )
        if log_path is not None:
            registrar(
                log_path,
                {
                    "timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                    "id": id_consulta,
                    "question": pregunta,
                    "status": "error",
                    "detail": str(exc),
                },
            )
        return 1

    problemas = validar_respuesta(respuesta, id_consulta)
    if problemas:
        print(
            "El servicio devolvió una respuesta que no cumple el contrato:\n- "
            + "\n- ".join(problemas)
        )
        if log_path is not None:
            registrar(
                log_path,
                {
                    "timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                    "id": id_consulta,
                    "question": pregunta,
                    "status": "error",
                    "detail": problemas,
                    "respuesta": respuesta,
                },
            )
        return 1

    print(formatear_respuesta(respuesta))
    if log_path is not None:
        registrar(
            log_path,
            {
                "timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                "id": id_consulta,
                "question": pregunta,
                **respuesta,
            },
        )
    return 0


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    parser = argparse.ArgumentParser(description="Bot de terminal del Centro Horizonte.")
    parser.add_argument("--config", default="config.json", help="Archivo de configuración.")
    parser.add_argument("--once", metavar="PREGUNTA", help="Responde una sola consulta y termina.")
    parser.add_argument(
        "--sin-registro",
        action="store_true",
        help="No guarda las conversaciones en data/terminal_log.jsonl.",
    )
    args = parser.parse_args(argv)

    try:
        config = cargar_configuracion(Path(args.config))
    except ErrorDeConfiguracion as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    log_path = None if args.sin_registro else config["state_file"].parent / LOG_POR_DEFECTO

    if args.once is not None:
        return responder(args.once, config, log_path)

    print("Bot del Centro Horizonte")
    print("Respondo con la documentación institucional. Escribí 'salir' para terminar.")
    print()

    while True:
        try:
            pregunta = input("Vos: ")
        except (EOFError, KeyboardInterrupt):
            print("\nHasta luego.")
            break

        if pregunta.strip().lower() in SALIR:
            print("Hasta luego.")
            break
        if not pregunta.strip():
            continue

        print("Bot:")
        responder(pregunta, config, log_path)
        print()


if __name__ == "__main__":
    raise SystemExit(main())
