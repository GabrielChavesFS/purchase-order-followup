import unittest
from pathlib import Path

import evidencia_email as e


class EvidenciaTest(unittest.TestCase):
    def test_conteudo_calculado_e_artefato_coincidente(self):
        pagina = e.gerar()
        html = Path(__file__).resolve().parents[1] / "exemplos" / "acompanhamento.html"
        self.assertEqual(html.read_text(encoding="utf-8"), pagina)
        ordens = [o for o in e.registros() if o.emissao <= e.ATUAL]
        pendentes = e.pendencias(ordens, e.ATUAL)
        self.assertTrue(all(o.emissao <= o.compras <= o.gerencia <= o.diretoria for o in ordens))
        anterior = e.pendencias(ordens, e.ANTERIOR)
        for nome in ("Gerência", "Diretoria"):
            a = sum(e.etapa(o, e.ANTERIOR) == nome for o in anterior)
            b = sum(e.etapa(o, e.ATUAL) == nome for o in pendentes)
            cor = "bad" if b > a else "good" if b < a else "note"
            self.assertIn(f'<td>{nome}</td><td>{a}</td><td>{b}</td><td><strong class="{cor}">{e.delta(a, b)}</strong></td>'.replace('class="', "class='").replace('">', "'>"), pagina)
        us = [o for o in ordens if o.diretoria <= e.ATUAL]
        partes = [
            ("Idade média das não autorizadas", ((e.ATUAL-o.emissao).days for o in pendentes)),
            ("Compras → Gerência", ((o.gerencia-o.compras).days for o in us)),
            ("Gerência → Diretoria", ((o.diretoria-o.gerencia).days for o in us)),
            ("Tempo total de aprovação", ((o.diretoria-o.compras).days for o in us)),
        ]
        for rotulo, valores in partes:
            self.assertIn(f"{rotulo}<strong>{e.duracao(valores)}</strong>", pagina)
        n, p, taxa, total = e.resumo(ordens, pendentes)
        self.assertEqual((n,p,taxa,total),(len(ordens),len(pendentes),f"{e.decimal(100*len(pendentes)/len(ordens))}%",e.moeda(sum(o.valor for o in pendentes))))
