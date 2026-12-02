#!/usr/bin/env python3
"""Prepara el entorno local del Centro Horizonte con un solo comando.

Hace todo lo que no requiere decisiones: levanta n8n, crea config.json, importa
el workflow, guarda la credencial de Gemini y activa el workflow. Solo pide la
clave de Gemini, que cada integrante obtiene en Google AI Studio.

Uso:
    python preparar.py
    python preparar.py --clave "AIza..."
    GEMINI_API_KEY=AIza... python preparar.py
"""

from __future__ import annotations

import argparse
import getpass
import json
import os
import pathlib
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request

RAIZ = pathlib.Path(__file__).resolve().parent
NOMBRE_WORKFLOW = "Consultas Centro Horizonte"
ID_CREDENCIAL = "CentroGeminiCH01"
NOMBRE_CREDENCIAL = "Google Gemini(PaLM) Api account"
PUERTO = os.environ.get("N8N_LOCAL_PORT", "5678")
URL_BASE = f"http://127.0.0.1:{PUERTO}"
WEBHOOK = f"{URL_BASE}/webhook/consultas"


class ErrorPreparacion(Exception):
    """Falla esperable: se muestra el mensaje y se corta con código 1."""


def ejecutar(comando: list[str], timeout: int = 300) -> subprocess.CompletedProcess:
    return subprocess.run(
        comando,
        cwd=RAIZ,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout,
    )


def compose(*args: str, timeout: int = 300) -> subprocess.CompletedProcess:
    return ejecutar(["docker", "compose", *args], timeout=timeout)


def paso(texto: str) -> None:
    print(f"\n== {texto}")


def ok(texto: str) -> None:
    print(f"   OK: {texto}")


def pedir_clave() -> str:
    if not sys.stdin.isatty():
        return ""
    print(
        "\nPegá tu clave de Gemini (no se muestra en pantalla).\n"
        "Se guarda cifrada dentro de n8n; no se escribe en el repositorio.\n"
        "Si todavía no la tenés, dejá vacío y seguí: después la agregás desde la web."
    )
    return getpass.getpass("Clave: ").strip()


def comprobar_docker() -> None:
    paso("Comprobando Docker")
    try:
        r = ejecutar(["docker", "info"], timeout=60)
    except FileNotFoundError:
        raise ErrorPreparacion(
            "No se encontró Docker. Instalá Docker Desktop y volvé a intentar."
        )
    if r.returncode != 0:
        raise ErrorPreparacion(
            "Docker no está iniciado. Abrí Docker Desktop, esperá a que diga "
            '"Running" y volvé a ejecutar este comando.'
        )
    r = compose("version")
    if r.returncode != 0:
        raise ErrorPreparacion("Docker Compose no está disponible.")
    ok("Docker y Docker Compose responden")


def levantar_n8n() -> None:
    paso("Levantando n8n (la primera vez descarga la imagen y puede tardar varios minutos)")
    r = compose("up", "-d", "--wait", timeout=600)
    if r.returncode != 0:
        detalle = (r.stderr or r.stdout).strip().splitlines()[-5:]
        raise ErrorPreparacion(
            "No se pudo levantar n8n:\n  " + "\n  ".join(detalle)
        )
    ok(f"n8n responde en {URL_BASE}")


def esperar_salud(intentos: int = 40) -> None:
    for _ in range(intentos):
        try:
            with urllib.request.urlopen(f"{URL_BASE}/healthz", timeout=2) as r:
                if r.status == 200:
                    return
        except (urllib.error.URLError, TimeoutError, OSError):
            pass
        time.sleep(2)
    raise ErrorPreparacion(
        "n8n no terminó de arrancar. Revisá los mensajes con:\n"
        "  docker compose logs --tail 100 n8n"
    )


def cuenta_creada() -> bool:
    try:
        with urllib.request.urlopen(f"{URL_BASE}/rest/settings", timeout=5) as r:
            datos = json.load(r)
    except (urllib.error.URLError, TimeoutError, OSError, ValueError):
        return False
    gestion = (datos.get("data") or {}).get("userManagement") or {}
    return gestion.get("showSetupOnFirstLoad") is False


def configurar_python() -> None:
    paso("Preparando config.json")
    destino = RAIZ / "config.json"
    if destino.exists():
        config = json.loads(destino.read_text(encoding="utf-8"))
        if config.get("webhook_url") != WEBHOOK:
            config["webhook_url"] = WEBHOOK
            destino.write_text(
                json.dumps(config, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
            )
            ok(f"config.json actualizado con {WEBHOOK}")
        else:
            ok("config.json ya estaba listo")
        return
    ejemplo = json.loads(
        (RAIZ / "config.example.json").read_text(encoding="utf-8")
    )
    ejemplo["webhook_url"] = WEBHOOK
    destino.write_text(
        json.dumps(ejemplo, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    ok("config.json creado a partir del ejemplo (no se sube a git)")


def copiar_al_contenedor(ruta_local: pathlib.Path, ruta_contenedor: str) -> None:
    r = compose("cp", str(ruta_local), f"n8n:{ruta_contenedor}")
    if r.returncode != 0:
        raise ErrorPreparacion(
            "No se pudo copiar un archivo al contenedor de n8n:\n"
            + (r.stderr or r.stdout).strip()
        )


def importar_credencial(clave: str) -> None:
    paso("Guardando la credencial de Gemini")
    contenido = [
        {
            "id": ID_CREDENCIAL,
            "name": NOMBRE_CREDENCIAL,
            "type": "googlePalmApi",
            "data": {"apiKey": clave},
        }
    ]
    with tempfile.TemporaryDirectory() as tmp:
        archivo = pathlib.Path(tmp) / "credencial.json"
        archivo.write_text(json.dumps(contenido), encoding="utf-8")
        copiar_al_contenedor(archivo, "/tmp/credencial.json")
    r = compose(
        "exec", "-T", "n8n", "n8n", "import:credentials",
        "--input=/tmp/credencial.json",
        "--include=id,name,type,data",
    )
    if r.returncode != 0 or "Successfully imported" not in (r.stdout + r.stderr):
        raise ErrorPreparacion(
            "n8n no pudo importar la credencial:\n"
            + (r.stderr or r.stdout).strip()
        )
    ok(f"credencial '{NOMBRE_CREDENCIAL}' guardada y cifrada por n8n")


def workflows_actuales() -> list[tuple[str, str]]:
    r = compose("exec", "-T", "n8n", "n8n", "list:workflow")
    salida = []
    for linea in (r.stdout or "").splitlines():
        if "|" in linea:
            identificador, nombre = linea.split("|", 1)
            salida.append((identificador.strip(), nombre.strip()))
    return salida


def importar_workflow(con_credencial: bool) -> str:
    paso("Importando el workflow")
    workflow = json.loads((RAIZ / "workflow.json").read_text(encoding="utf-8"))
    workflow["name"] = NOMBRE_WORKFLOW

    previos = [ident for ident, nombre in workflows_actuales() if nombre == NOMBRE_WORKFLOW]
    if previos:
        workflow["id"] = previos[0]
        ok(f"se actualiza el workflow existente ({previos[0]})")
    else:
        workflow.pop("id", None)

    for nodo in workflow.get("nodes", []):
        if nodo.get("name") == "Gemini" and con_credencial:
            nodo["credentials"] = {
                "googlePalmApi": {"id": ID_CREDENCIAL, "name": NOMBRE_CREDENCIAL}
            }

    with tempfile.TemporaryDirectory() as tmp:
        archivo = pathlib.Path(tmp) / "workflow.json"
        archivo.write_text(
            json.dumps(workflow, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        copiar_al_contenedor(archivo, "/tmp/workflow.json")

    r = compose(
        "exec", "-T", "n8n", "n8n", "import:workflow",
        "--input=/tmp/workflow.json",
    )
    if r.returncode != 0 or "Successfully imported" not in (r.stdout + r.stderr):
        raise ErrorPreparacion(
            "n8n no pudo importar el workflow:\n"
            + (r.stderr or r.stdout).strip()
        )

    actuales = workflows_actuales()
    coincidencias = [ident for ident, nombre in actuales if nombre == NOMBRE_WORKFLOW]
    if not coincidencias:
        raise ErrorPreparacion("El workflow se importó pero no aparece en la lista.")
    identificador = coincidencias[0]
    ok(f"workflow importado ({identificador})")
    return identificador


def esperar_webhook(intentos: int = 30) -> None:
    """Espera a que n8n registre la URL de producción tras activar el workflow."""
    for _ in range(intentos):
        try:
            with urllib.request.urlopen(WEBHOOK, timeout=3) as r:
                cuerpo = r.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            cuerpo = e.read().decode("utf-8", "replace")
        except (urllib.error.URLError, TimeoutError, OSError):
            cuerpo = ""
        if "Did you mean to make a POST request" in cuerpo:
            return
        time.sleep(2)
    raise ErrorPreparacion(
        "El workflow figura activo pero el Webhook todavía no responde. "
        f"Abrí {URL_BASE}, revisá que el workflow esté en Active y volvé a "
        "ejecutar el script."
    )


def activar_workflow(identificador: str) -> None:
    paso("Activando el workflow")
    r = compose(
        "exec", "-T", "n8n", "n8n", "update:workflow",
        f"--id={identificador}", "--active=true",
    )
    if r.returncode != 0:
        raise ErrorPreparacion(
            "No se pudo activar el workflow:\n" + (r.stderr or r.stdout).strip()
        )
    r = compose("restart", "n8n")
    if r.returncode != 0:
        raise ErrorPreparacion("No se pudo reiniciar n8n para aplicar el cambio.")
    esperar_salud()
    esperar_webhook()
    ok("workflow activo y Webhook disponible")


def probar_consulta() -> None:
    paso("Probando una consulta real contra Gemini")
    cuerpo = json.dumps(
        {"id": "verificacion", "question": "¿Cuánto dura Programación Inicial?"}
    ).encode("utf-8")

    datos = None
    for intento in range(6):
        pedido = urllib.request.Request(
            WEBHOOK,
            data=cuerpo,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(pedido, timeout=90) as r:
                datos = json.load(r)
            break
        except urllib.error.HTTPError as e:
            # n8n tarda unos segundos en registrar el Webhook tras reiniciar.
            if e.code == 404 and intento < 5:
                time.sleep(3)
                continue
            raise ErrorPreparacion(
                f"El Webhook respondió HTTP {e.code}. "
                "Si dice 404, el workflow no quedó activo; volvé a ejecutar el "
                "script. Si dice 500, revisá la clave de Gemini (puede estar "
                "vencida) o esperá un minuto si se agotó la cuota."
            )
        except (urllib.error.URLError, TimeoutError, OSError) as e:
            if intento < 5:
                time.sleep(3)
                continue
            raise ErrorPreparacion(f"No se pudo consultar el Webhook: {e}")

    if datos is None:
        raise ErrorPreparacion("El Webhook no respondió después de varios intentos.")
    if datos.get("status") == "resolved":
        ok(f"respuesta: {datos.get('answer', '').splitlines()[0][:90]}")
    else:
        ok(f"el Webhook respondió con estado '{datos.get('status')}'")


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")

    parser = argparse.ArgumentParser(
        description="Prepara n8n, config.json, la credencial y el workflow."
    )
    parser.add_argument(
        "--clave",
        help="Clave de Gemini. Si se omite, se pide por teclado o se lee "
        "de la variable GEMINI_API_KEY.",
    )
    parser.add_argument(
        "--probar",
        action="store_true",
        help="Al terminar, envía una consulta real para verificar todo.",
    )
    parser.add_argument(
        "--sin-clave",
        action="store_true",
        help="No pide ni importa la clave: deja la credencial que ya exista.",
    )
    args = parser.parse_args()

    print("Preparación del Centro Horizonte")
    print(f"Carpeta: {RAIZ}")

    try:
        comprobar_docker()
        levantar_n8n()
        esperar_salud()

        if not cuenta_creada():
            print(
                "\nFalta crear la cuenta local de n8n (es distinta de la de Google).\n"
                f"1. Abrí {URL_BASE} en el navegador.\n"
                "2. Completá el formulario de la primera vez y guardá el correo y "
                "la contraseña.\n"
                "3. Volvé a ejecutar: python preparar.py\n"
            )
            return 0

        configurar_python()

        clave = (args.clave or os.environ.get("GEMINI_API_KEY") or "").strip()
        if not clave and not args.sin_clave:
            clave = pedir_clave()
        if clave:
            importar_credencial(clave)

        existentes = [
            ident
            for ident, nombre in workflows_actuales()
            if nombre == NOMBRE_WORKFLOW
        ]
        if existentes and not clave:
            identificador = existentes[0]
            print(
                "\n   Sin clave: se conserva el workflow ya importado "
                f"({identificador})."
            )
        else:
            if not clave:
                print(
                    "\n   Sin clave: el workflow se importa igual.\n"
                    "   Después abrí el nodo Gemini en n8n y elegí tu credencial."
                )
            identificador = importar_workflow(con_credencial=bool(clave))

        activar_workflow(identificador)
        if args.probar and clave:
            probar_consulta()

        print("\nTodo listo.")
        print(f"  n8n:     {URL_BASE}")
        print(f"  Webhook: {WEBHOOK}")
        if not clave:
            if existentes:
                print(
                    "  Se conservó el workflow y la credencial que ya tenía. "
                    "Si el bot no responde, revisá el nodo Gemini en n8n."
                )
            else:
                print(
                    "  Falta: crear la credencial de Gemini y asignarla al "
                    "nodo Gemini."
                )
        else:
            print("  Credencial de Gemini configurada y workflow activo.")
        print("\nProbalo con:")
        print('  python bot.py')
        print('  python bot.py --once "¿Qué cursos ofrece el Centro Horizonte?"')
        print('  python -m unittest discover -s tests -p "test_*.py"')
        return 0
    except ErrorPreparacion as e:
        print(f"\nERROR: {e}", file=sys.stderr)
        return 1
    except subprocess.TimeoutExpired:
        print(
            "\nERROR: una operación de Docker tardó demasiado. "
            "Revisá Docker Desktop y volvé a ejecutar.",
            file=sys.stderr,
        )
        return 1


if __name__ == "__main__":
    sys.exit(main())
