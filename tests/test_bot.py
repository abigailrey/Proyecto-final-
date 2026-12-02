#!/usr/bin/env python3
"""Pruebas del bot de terminal, sin n8n ni Gemini."""

from __future__ import annotations

import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

import bot  # noqa: E402


def respuesta(status: str = "resolved") -> dict:
    if status == "resolved":
        return {
            "id": "terminal_prueba",
            "category": "institucion",
            "status": "resolved",
            "answer": "La atención es por correo.",
            "reason": None,
            "sources": ["institucion"],
        }
    return {
        "id": "terminal_prueba",
        "category": "inscripciones",
        "status": "needs_review",
        "answer": None,
        "reason": "No hay información publicada sobre becas.",
        "sources": ["inscripciones"],
    }


class PruebasFormato(unittest.TestCase):
    def test_resolved_muestra_respuesta_y_fuentes(self) -> None:
        texto = bot.formatear_respuesta(respuesta())
        self.assertIn("La atención es por correo.", texto)
        self.assertIn("Fuentes: institucion", texto)

    def test_needs_review_avisa_derivacion(self) -> None:
        texto = bot.formatear_respuesta(respuesta("needs_review"))
        self.assertIn("Derivo tu consulta al área humana", texto)
        self.assertIn("No hay información publicada sobre becas.", texto)

    def test_nuevo_id_tiene_prefijo(self) -> None:
        self.assertTrue(bot.nuevo_id().startswith("terminal_"))


class PruebasResponder(unittest.TestCase):
    def _config(self) -> dict:
        return {"webhook_url": "http://127.0.0.1:1/webhook"}

    def test_consulta_vacia_no_llama(self) -> None:
        with patch("bot.call_n8n") as llamada:
            salida = io.StringIO()
            with redirect_stdout(salida):
                codigo = bot.responder("   ", self._config())
        llamada.assert_not_called()
        self.assertEqual(codigo, 2)
        self.assertIn("Escribí una consulta", salida.getvalue())

    def test_respuesta_valida_se_muestra_y_registra(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            log = Path(tmp) / "terminal_log.jsonl"
            with patch("bot.nuevo_id", return_value="terminal_prueba"), patch(
                "bot.call_n8n", return_value=respuesta()
            ):
                salida = io.StringIO()
                with redirect_stdout(salida):
                    codigo = bot.responder("¿Cómo contacto?", self._config(), log)
            self.assertEqual(codigo, 0)
            self.assertIn("La atención es por correo.", salida.getvalue())
            linea = json.loads(log.read_text(encoding="utf-8").strip())
            self.assertEqual(linea["status"], "resolved")
            self.assertEqual(linea["question"], "¿Cómo contacto?")

    def test_derivacion_se_muestra(self) -> None:
        with patch("bot.nuevo_id", return_value="terminal_prueba"), patch(
            "bot.call_n8n", return_value=respuesta("needs_review")
        ):
            salida = io.StringIO()
            with redirect_stdout(salida):
                codigo = bot.responder("¿Hay becas?", self._config())
        self.assertEqual(codigo, 0)
        self.assertIn("Derivo tu consulta al área humana", salida.getvalue())

    def test_contrato_roto_devuelve_error(self) -> None:
        with patch("bot.call_n8n", return_value={"id": "otro"}):
            salida = io.StringIO()
            with redirect_stdout(salida):
                codigo = bot.responder("¿Consulta?", self._config())
        self.assertEqual(codigo, 1)
        self.assertIn("no cumple el contrato", salida.getvalue())

    def test_fallo_webhook_devuelve_error(self) -> None:
        with patch("bot.call_n8n", side_effect=bot.WebhookError("HTTP 500")):
            salida = io.StringIO()
            with redirect_stdout(salida):
                codigo = bot.responder("¿Consulta?", self._config())
        self.assertEqual(codigo, 1)
        self.assertIn("No pude comunicarme", salida.getvalue())
        self.assertIn("HTTP 500", salida.getvalue())


if __name__ == "__main__":
    unittest.main()
