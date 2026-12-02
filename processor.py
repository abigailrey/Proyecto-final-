#!/usr/bin/env python3
"""Procesador de consultas del Centro Horizonte.

Lee las consultas de ``inbox/``, las envía al Webhook de n8n, valida el
contrato de respuesta y conserva el estado en un archivo JSON entre
ejecuciones.

Uso:
    python processor.py [--config config.json]

Solo usa la biblioteca estándar. Los archivos se leen y escriben en UTF-8.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from http_client import WebhookError, call_n8n

# --- Constantes del contrato (especificacion_tecnica.md) --------------------

CATEGORIAS_VALIDAS = {
    "institucion",
    "cursos",
    "inscripciones",
    "horarios",
    "calendario",
    "certificaciones",
    "fuera_de_alcance",
}

FUENTES_VALIDAS = {
    "institucion",
    "cursos",
    "inscripciones",
    "calendario",
    "certificaciones",
}

ESTADOS_FINALES = {"resolved", "needs_review"}
ESTADOS_VALIDOS = ESTADOS_FINALES | {"error"}
CAMPOS_OBLIGATORIOS = ("id", "category", "status", "answer", "reason", "sources")


# --- Excepciones propias ----------------------------------------------------

class ErrorDeConfiguracion(Exception):
    """La configuración falta o no es utilizable."""


class ErrorDeEstado(Exception):
    """El archivo de estado existe pero no se puede interpretar."""


# --- Utilidades -------------------------------------------------------------

def ahora() -> str:
    """Marca de tiempo UTC en formato ISO 8601 (segundos)."""
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def resolver_ruta(base: Path, valor: str) -> Path:
    """Resuelve una ruta relativa al directorio del archivo de configuración."""
    ruta = Path(valor)
    return ruta if ruta.is_absolute() else (base / ruta)


# --- Configuración y estado -------------------------------------------------

def cargar_configuracion(ruta: Path) -> dict[str, Any]:
    """Lee y valida config.json. Lanza ErrorDeConfiguracion si no sirve."""
    if not ruta.is_file():
        raise ErrorDeConfiguracion(
            f"No se encontró el archivo de configuración '{ruta}'. "
            "Copiá config.example.json a config.json y ajustá la URL del Webhook."
        )

    try:
        datos = json.loads(ruta.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ErrorDeConfiguracion(
            f"'{ruta}' no es JSON válido: {exc.msg} (línea {exc.lineno})."
        ) from exc
    except (OSError, UnicodeError) as exc:
        raise ErrorDeConfiguracion(f"No se pudo leer '{ruta}': {exc}") from exc

    if not isinstance(datos, dict):
        raise ErrorDeConfiguracion(f"'{ruta}' debe contener un objeto JSON.")

    faltantes = [c for c in ("webhook_url", "inbox_dir", "state_file") if c not in datos]
    if faltantes:
        raise ErrorDeConfiguracion(
            "Faltan claves en la configuración: " + ", ".join(faltantes) + "."
        )

    for clave in ("webhook_url", "inbox_dir", "state_file"):
        if not isinstance(datos[clave], str) or not datos[clave].strip():
            raise ErrorDeConfiguracion(f"La clave '{clave}' debe ser un texto no vacío.")

    if not datos["webhook_url"].startswith(("http://", "https://")):
        raise ErrorDeConfiguracion("'webhook_url' debe empezar con http:// o https://.")

    base = ruta.resolve().parent
    return {
        "webhook_url": datos["webhook_url"].strip(),
        "inbox_dir": resolver_ruta(base, datos["inbox_dir"].strip()),
        "state_file": resolver_ruta(base, datos["state_file"].strip()),
    }


def cargar_estado(ruta: Path) -> dict[str, dict[str, Any]]:
    """Carga el estado previo.

    Si el archivo no existe, devuelve un diccionario vacío. Si existe pero no
    es un JSON válido o no respeta la forma esperada, lanza ErrorDeEstado sin
    modificar el archivo: nunca se sobrescribe silenciosamente.
    """
    if not ruta.exists():
        return {}

    try:
        texto = ruta.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as exc:
        raise ErrorDeEstado(f"No se pudo leer el estado '{ruta}': {exc}") from exc

    try:
        estado = json.loads(texto)
    except json.JSONDecodeError as exc:
        raise ErrorDeEstado(
            f"El archivo de estado '{ruta}' no es JSON válido "
            f"({exc.msg}, línea {exc.lineno}). Se conserva sin cambios; "
            "revisalo o movelo antes de volver a ejecutar."
        ) from exc

    if not isinstance(estado, dict):
        raise ErrorDeEstado(
            f"El archivo de estado '{ruta}' debe contener un objeto JSON "
            "indexado por identificador. Se conserva sin cambios."
        )

    for clave, entrada in estado.items():
        if not isinstance(clave, str) or not clave.strip():
            raise ErrorDeEstado(
                f"El archivo de estado '{ruta}' tiene una clave inválida: {clave!r}."
            )
        if not isinstance(entrada, dict):
            raise ErrorDeEstado(
                f"El archivo de estado '{ruta}' tiene una entrada que no es un objeto: '{clave}'."
            )
        if entrada.get("status") not in ESTADOS_VALIDOS:
            raise ErrorDeEstado(
                f"El archivo de estado '{ruta}' tiene un estado desconocido en '{clave}': "
                f"{entrada.get('status')!r}."
            )

    return estado


def guardar_estado(ruta: Path, estado: dict[str, dict[str, Any]]) -> None:
    """Escribe el estado de forma atómica (archivo temporal + reemplazo)."""
    ruta.parent.mkdir(parents=True, exist_ok=True)
    temporal = ruta.with_name(ruta.name + ".tmp")
    with temporal.open("w", encoding="utf-8", newline="\n") as archivo:
        json.dump(estado, archivo, ensure_ascii=False, indent=2, sort_keys=True)
        archivo.write("\n")
    os.replace(temporal, ruta)


# --- Consultas --------------------------------------------------------------

def listar_consultas(inbox: Path) -> list[tuple[str, Path]]:
    """Devuelve (identificador, ruta) de cada .txt del inbox, en orden."""
    if not inbox.is_dir():
        raise ErrorDeConfiguracion(f"El inbox '{inbox}' no existe o no es una carpeta.")
    return [(ruta.stem, ruta) for ruta in sorted(inbox.glob("*.txt")) if ruta.is_file()]


def leer_consulta(ruta: Path) -> str:
    """Lee una consulta y quita espacios y saltos de línea de los extremos."""
    return ruta.read_text(encoding="utf-8").strip()


# --- Validación del contrato ------------------------------------------------

def validar_respuesta(respuesta: dict[str, Any], id_esperado: str) -> list[str]:
    """Devuelve la lista de incumplimientos del contrato (vacía si es válida)."""
    problemas: list[str] = []

    for campo in CAMPOS_OBLIGATORIOS:
        if campo not in respuesta:
            problemas.append(f"falta el campo '{campo}'")
    if problemas:
        return problemas

    if respuesta["id"] != id_esperado:
        problemas.append(
            f"el id devuelto ({respuesta['id']!r}) no coincide con el enviado ({id_esperado!r})"
        )

    categoria = respuesta["category"]
    if not isinstance(categoria, str) or categoria not in CATEGORIAS_VALIDAS:
        problemas.append(f"categoría inválida: {categoria!r}")

    estado = respuesta["status"]
    if not isinstance(estado, str) or estado not in ESTADOS_FINALES:
        problemas.append(f"estado inválido: {estado!r}")

    answer = respuesta["answer"]
    reason = respuesta["reason"]

    if estado == "resolved":
        if not isinstance(answer, str) or not answer.strip():
            problemas.append("con estado resolved, 'answer' debe ser un texto no vacío")
        if reason is not None:
            problemas.append("con estado resolved, 'reason' debe ser null")
    elif estado == "needs_review":
        if answer is not None:
            problemas.append("con estado needs_review, 'answer' debe ser null")
        if not isinstance(reason, str) or not reason.strip():
            problemas.append("con estado needs_review, 'reason' debe ser un texto no vacío")

    fuentes = respuesta["sources"]
    if not isinstance(fuentes, list):
        problemas.append("'sources' debe ser una lista")
    else:
        no_texto = [f for f in fuentes if not isinstance(f, str)]
        if no_texto:
            problemas.append("'sources' solo puede contener textos")
        cadenas = [f for f in fuentes if isinstance(f, str)]
        invalidas = sorted({f for f in cadenas if f not in FUENTES_VALIDAS})
        if invalidas:
            problemas.append("fuentes no válidas: " + ", ".join(invalidas))
        if len(set(cadenas)) != len(cadenas):
            problemas.append("'sources' tiene fuentes duplicadas")
        if estado == "resolved" and not cadenas:
            problemas.append("con estado resolved, 'sources' debe citar al menos una fuente")

    return problemas


# --- Entradas del estado ----------------------------------------------------

def entrada_final(respuesta: dict[str, Any]) -> dict[str, Any]:
    """Resume una respuesta válida para guardarla en el estado."""
    return {
        "status": respuesta["status"],
        "category": respuesta["category"],
        "answer": respuesta["answer"],
        "reason": respuesta["reason"],
        "sources": list(respuesta["sources"]),
        "updated_at": ahora(),
    }


def entrada_error(
    motivo: str,
    intentos: int,
    detalle: Any | None = None,
) -> dict[str, Any]:
    """Registra un fallo técnico reintentable en la próxima ejecución."""
    entrada: dict[str, Any] = {
        "status": "error",
        "category": None,
        "answer": None,
        "reason": motivo,
        "sources": [],
        "attempts": intentos,
        "updated_at": ahora(),
    }
    if detalle is not None:
        entrada["detail"] = detalle
    return entrada


# --- Presentación por terminal ---------------------------------------------

def mostrar_resultado(id_consulta: str, entrada: dict[str, Any]) -> None:
    estado = entrada["status"]
    if estado == "resolved":
        fuentes = ", ".join(entrada["sources"]) or "ninguna"
        print(f"[{id_consulta}] resolved · {entrada['category']} · fuentes: {fuentes}")
        print(f"    {entrada['answer']}")
    elif estado == "needs_review":
        fuentes = ", ".join(entrada["sources"]) or "ninguna"
        print(f"[{id_consulta}] needs_review · {entrada['category']} · fuentes: {fuentes}")
        print(f"    Derivada al área humana: {entrada['reason']}")
    else:
        print(f"[{id_consulta}] error (intento {entrada.get('attempts', 1)})")
        print(f"    {entrada['reason']}")


# --- Flujo principal --------------------------------------------------------

def procesar(
    config: dict[str, Any],
    estado: dict[str, dict[str, Any]],
) -> dict[str, int]:
    """Recorre el inbox, envía lo pendiente y guarda el estado tras cada caso."""
    consultas = listar_consultas(config["inbox_dir"])
    resumen = {
        "total": len(consultas),
        "resueltas": 0,
        "revision": 0,
        "errores": 0,
        "omitidas": 0,
    }

    if not consultas:
        print("El inbox está vacío: no se envían solicitudes.")
        return resumen

    for id_consulta, ruta in consultas:
        anterior = estado.get(id_consulta)
        if anterior and anterior.get("status") in ESTADOS_FINALES:
            print(f"[{id_consulta}] omitida: ya está {anterior['status']}.")
            resumen["omitidas"] += 1
            continue

        intentos = int((anterior or {}).get("attempts", 0)) + 1

        try:
            pregunta = leer_consulta(ruta)
        except (OSError, UnicodeError) as exc:
            entrada = entrada_error(f"No se pudo leer el archivo: {exc}", intentos)
            estado[id_consulta] = entrada
            guardar_estado(config["state_file"], estado)
            mostrar_resultado(id_consulta, entrada)
            resumen["errores"] += 1
            continue

        if not pregunta:
            entrada = entrada_error(
                "La consulta está vacía; no se envió a n8n.", intentos
            )
            estado[id_consulta] = entrada
            guardar_estado(config["state_file"], estado)
            mostrar_resultado(id_consulta, entrada)
            resumen["errores"] += 1
            continue

        try:
            respuesta = call_n8n(
                config["webhook_url"],
                {"id": id_consulta, "question": pregunta},
            )
        except WebhookError as exc:
            entrada = entrada_error(str(exc), intentos)
            estado[id_consulta] = entrada
            guardar_estado(config["state_file"], estado)
            mostrar_resultado(id_consulta, entrada)
            resumen["errores"] += 1
            continue

        problemas = validar_respuesta(respuesta, id_consulta)
        if problemas:
            motivo = "La respuesta no cumple el contrato JSON: " + "; ".join(problemas)
            entrada = entrada_error(motivo, intentos, detalle=respuesta)
            estado[id_consulta] = entrada
            guardar_estado(config["state_file"], estado)
            mostrar_resultado(id_consulta, entrada)
            resumen["errores"] += 1
            continue

        entrada = entrada_final(respuesta)
        estado[id_consulta] = entrada
        guardar_estado(config["state_file"], estado)
        mostrar_resultado(id_consulta, entrada)
        if entrada["status"] == "resolved":
            resumen["resueltas"] += 1
        else:
            resumen["revision"] += 1

    return resumen


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    parser = argparse.ArgumentParser(
        description="Procesa las consultas del inbox con el workflow de n8n."
    )
    parser.add_argument(
        "--config",
        default="config.json",
        help="Ruta al archivo de configuración (por defecto: config.json).",
    )
    args = parser.parse_args(argv)

    try:
        config = cargar_configuracion(Path(args.config))
        estado = cargar_estado(config["state_file"])
    except (ErrorDeConfiguracion, ErrorDeEstado) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    try:
        resumen = procesar(config, estado)
    except ErrorDeConfiguracion as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    print(
        "Resumen: {total} consultas · {resueltas} resueltas · "
        "{revision} derivadas · {errores} errores · {omitidas} omitidas".format(**resumen)
    )
    print(f"Estado guardado en: {config['state_file']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
