import unittest
from datetime import date
from pathlib import Path

from followup import classificar, dias_uteis, renderizar, triar

CORTE = date(2026, 8, 12)
DADOS = Path(__file__).resolve().parents[1] / "exemplos"


class FollowupTest(unittest.TestCase):
    def test_etapas_e_papeis(self):
        grupos, revisoes = triar(DADOS, CORTE)
        self.assertEqual({k: len(v) for k, v in grupos.items()}, {"Compras": 2, "Gerência": 1, "Diretoria": 1})
        self.assertEqual(grupos["Gerência"][0], ("OC-A12", 1, 5, "Equipe Azul", "Ivo Modelo", "Noa Modelo"))
        self.assertIn("OC-A15", revisoes)

    def test_reabertura_reinicia_etapa_e_prazo(self):
        grupos, _ = triar(DADOS, CORTE)
        self.assertEqual(grupos["Compras"][1], ("OC-A14", 2, 2, "Equipe Cinza", "Sol Modelo", "—"))

    def test_dias_uteis(self):
        self.assertEqual(dias_uteis(date(2026, 8, 7), date(2026, 8, 10)), 1)
        self.assertEqual(dias_uteis(CORTE, CORTE), 0)

    def test_ordem_de_leitura_e_eventos_repetidos(self):
        abertura = ("1", "2026-08-03", "abertura", "", "")
        atribuicao = ("1", "2026-08-03", "atribuicao", "Compras", "Lia")
        self.assertEqual(classificar([atribuicao, abertura, abertura], CORTE)[:3], ("Compras", 7, "Lia"))

    def test_atribuicao_ambigua(self):
        with self.assertRaisesRegex(ValueError, "inequívoca"):
            classificar([
                ("1", "2026-08-03", "abertura", "", ""),
                ("1", "2026-08-03", "atribuicao", "Compras", "Lia"),
                ("1", "2026-08-04", "atribuicao", "Compras", "Sol"),
            ], CORTE)

    def test_html_escapa_dados(self):
        pagina = renderizar({"Compras": [("<ordem>", 2, 1, "<contrato>", "Lia", "—")]}, {"<revisão>": "<motivo>"}, CORTE)
        for texto in ("&lt;ordem&gt;", "&lt;contrato&gt;", "&lt;revisão&gt;", "&lt;motivo&gt;", "Reaberta"):
            self.assertIn(texto, pagina)
