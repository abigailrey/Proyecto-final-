#!/usr/bin/env python3
"""Pruebas automáticas del procesador, sin n8n ni Gemini.

Uso:
    python -m unittest discover -s tests -p "test_*.py"
"""

from __future__ import annotations

import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

import processor  # noqa: E402


def respuesta(
    id_consulta: str,
    *,
    status: str = "resolved",
    category: str = "institucion",
    answer: str | None = "Respuesta de prueba.",
    reason: str | None = None,
    sources: list[str] | None = None,
) -> dict:
    if status == "needs_review":
        answer = None
        reason = reason or "Falta información."
    return {
        "id": id_consulta,
        "category": category,
        "status": status,
        "answer": answer,
        "reason": reason,
        "sources": ["institucion"] if sources is None else sources,
    }


class PruebasValidacion(unittest.TestCase):
    def test_resolved_valido(self) -> None:
        self.assertEqual(processor.validar_respuesta(respuesta("c1"), "c1"), [])

    def test_needs_review_valido_sin_fuentes(self) -> None:
        datos = respuesta("c1", status="needs_review", sources=[])
        self.assertEqual(processor.validar_respuesta(datos, "c1"), [])

    def test_incumplimientos(self) -> None:
        casos = {
            "campo faltante": (
                {k: v for k, v in respuesta("c1").items() if k != "answer"},
                "falta el campo 'answer'",
            ),
            "id distinto": (respuesta("otro"), "no coincide con el enviado"),
            "categoria invalida": (respuesta("c1", category="otra"), "categoría inválida"),
            "categoria no texto": (respuesta("c1", category=["cursos"]), "categoría inválida"),
            "estado invalido": (respuesta("c1", status="error"), "estado inválido"),
            "estado no texto": (respuesta("c1", status={}), "estado inválido"),
            "resolved sin answer": (respuesta("c1", answer="  "), "answer' debe ser un texto"),
            "resolved con reason": (respuesta("c1", reason="algo"), "reason' debe ser null"),
            "revision con answer": (
                {**respuesta("c1", status="needs_review", sources=[]), "answer": "algo"},
                "answer' debe ser null",
            ),
            "revision sin reason": (
                respuesta("c1", status="needs_review", reason=" ", sources=[]),
                "reason' debe ser un texto",
            ),
            "sources no lista": (respuesta("c1", sources="institucion"), "'sources' debe ser una lista"),
            "sources con numero": (respuesta("c1", sources=["institucion", 1]), "solo puede contener textos"),
            "fuente horarios": (respuesta("c1", sources=["horarios"]), "fuentes no válidas: horarios"),
            "fuentes duplicadas": (
                respuesta("c1", sources=["cursos", "cursos"]),
                "fuentes duplicadas",
            ),
            "resolved sin fuentes": (respuesta("c1", sources=[]), "al menos una fuente"),
        }
        for nombre, (datos, esperado) in casos.items():
            with self.subTest(nombre):
                problemas = processor.validar_respuesta(datos, "c1")
                self.assertTrue(
                    any(esperado in p for p in problemas),
                    f"{nombre}: se esperaba «{esperado}» en {problemas}",
                )


class PruebasEstado(unittest.TestCase):
    def test_estado_inexistente(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(processor.cargar_estado(Path(tmp) / "no.json"), {})

    def test_estado_corrupto_no_se_modifica(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            ruta = Path(tmp) / "state.json"
            ruta.write_text('{"consulta_001": ', encoding="utf-8")
            original = ruta.read_bytes()
            with self.assertRaises(processor.ErrorDeEstado):
                processor.cargar_estado(ruta)
            self.assertEqual(ruta.read_bytes(), original)

    def test_estado_con_forma_invalida(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            ruta = Path(tmp) / "state.json"
            for contenido in ("[]", '{"consulta_001": "texto"}', '{"x": {"status": "otro"}}'):
                with self.subTest(contenido=contenido):
                    ruta.write_text(contenido, encoding="utf-8")
                    with self.assertRaises(processor.ErrorDeEstado):
                        processor.cargar_estado(ruta)

    def test_guardar_es_atomico_y_legible(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            ruta = Path(tmp) / "data" / "state.json"
            estado = {"consulta_001": {"status": "resolved"}}
            processor.guardar_estado(ruta, estado)
            self.assertEqual(json.loads(ruta.read_text(encoding="utf-8")), estado)
            self.assertFalse((ruta.parent / "state.json.tmp").exists())


class PruebasInbox(unittest.TestCase):
    def test_listar_ordenado_y_leer_utf8(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            inbox = Path(tmp)
            (inbox / "consulta_002.txt").write_text("  ¿Cuánto cuesta?  \n", encoding="utf-8")
            (inbox / "consulta_001.txt").write_text("Hola", encoding="utf-8")
            (inbox / "nota.md").write_text("ignorar", encoding="utf-8")
            consultas = processor.listar_consultas(inbox)
            self.assertEqual([c[0] for c in consultas], ["consulta_001", "consulta_002"])
            self.assertEqual(processor.leer_consulta(consultas[1][1]), "¿Cuánto cuesta?")


class PruebasProcesar(unittest.TestCase):
    def _config(self, tmp: str) -> dict:
        base = Path(tmp)
        (base / "inbox").mkdir()
        return {
            "webhook_url": "http://127.0.0.1:1/webhook",
            "inbox_dir": base / "inbox",
            "state_file": base / "data" / "state.json",
        }

    def _escribir(self, config: dict, id_consulta: str, texto: str = "¿Consulta?") -> None:
        (config["inbox_dir"] / f"{id_consulta}.txt").write_text(texto, encoding="utf-8")

    def test_resuelve_y_persiste(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            config = self._config(tmp)
            self._escribir(config, "consulta_001")
            with patch("processor.call_n8n", return_value=respuesta("consulta_001")) as llamada:
                with redirect_stdout(io.StringIO()):
                    resumen = processor.procesar(config, {})
            llamada.assert_called_once()
            self.assertEqual(resumen["resueltas"], 1)
            guardado = json.loads(config["state_file"].read_text(encoding="utf-8"))
            self.assertEqual(guardado["consulta_001"]["status"], "resolved")

    def test_omite_finalizadas_sin_llamar(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            config = self._config(tmp)
            self._escribir(config, "consulta_001")
            estado = {"consulta_001": {"status": "needs_review"}}
            with patch("processor.call_n8n") as llamada:
                with redirect_stdout(io.StringIO()):
                    resumen = processor.procesar(config, estado)
            llamada.assert_not_called()
            self.assertEqual(resumen["omitidas"], 1)

    def test_reintenta_error_y_limpia_attempts(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            config = self._config(tmp)
            self._escribir(config, "consulta_001")
            estado = {"consulta_001": {"status": "error", "attempts": 2}}
            with patch("processor.call_n8n", return_value=respuesta("consulta_001")):
                with redirect_stdout(io.StringIO()):
                    processor.procesar(config, estado)
            self.assertEqual(estado["consulta_001"]["status"], "resolved")
            self.assertNotIn("attempts", estado["consulta_001"])

    def test_contrato_roto_queda_en_error(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            config = self._config(tmp)
            self._escribir(config, "consulta_001")
            with patch("processor.call_n8n", return_value=respuesta("otro_id")):
                with redirect_stdout(io.StringIO()):
                    resumen = processor.procesar(config, {})
            entrada = processor.cargar_estado(config["state_file"])["consulta_001"]
            self.assertEqual(resumen["errores"], 1)
            self.assertEqual(entrada["status"], "error")
            self.assertEqual(entrada["attempts"], 1)
            self.assertIn("detail", entrada)

    def test_consulta_vacia_no_llama(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            config = self._config(tmp)
            self._escribir(config, "consulta_001", "   \n")
            with patch("processor.call_n8n") as llamada:
                with redirect_stdout(io.StringIO()):
                    resumen = processor.procesar(config, {})
            llamada.assert_not_called()
            entrada = processor.cargar_estado(config["state_file"])["consulta_001"]
            self.assertEqual(resumen["errores"], 1)
            self.assertIn("vacía", entrada["reason"])

    def test_fallo_webhook_queda_en_error(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            config = self._config(tmp)
            self._escribir(config, "consulta_001")
            with patch("processor.call_n8n", side_effect=processor.WebhookError("HTTP 500")):
                with redirect_stdout(io.StringIO()):
                    resumen = processor.procesar(config, {})
            entrada = processor.cargar_estado(config["state_file"])["consulta_001"]
            self.assertEqual(resumen["errores"], 1)
            self.assertEqual(entrada["reason"], "HTTP 500")

    def test_main_aborta_con_estado_corrupto(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            (base / "inbox").mkdir()
            (base / "estado.json").write_text("{", encoding="utf-8")
            config = base / "config.json"
            config.write_text(
                json.dumps(
                    {
                        "webhook_url": "http://127.0.0.1:1/webhook",
                        "inbox_dir": "inbox",
                        "state_file": "estado.json",
                    }
                ),
                encoding="utf-8",
            )
            with redirect_stderr(io.StringIO()):
                codigo = processor.main(["--config", str(config)])
            self.assertEqual(codigo, 2)
            self.assertEqual((base / "estado.json").read_text(encoding="utf-8"), "{")


if __name__ == "__main__":
    unittest.main()
