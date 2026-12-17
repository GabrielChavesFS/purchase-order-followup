"""Gera um resumo local de eventos fictícios de aprovação."""
import argparse
import csv
from collections import defaultdict
from datetime import date
from html import escape
from pathlib import Path

ETAPAS = ("Compras", "Gerência", "Diretoria")


def ler(pasta, arquivo, campos):
    with (pasta / arquivo).open(encoding="utf-8-sig", newline="") as fonte:
        leitor = csv.reader(fonte, strict=True)
        if next(leitor, None) != list(campos):
            raise ValueError(f"{arquivo}: cabeçalho inválido")
        for linha in leitor:
            if len(linha) != len(campos):
                raise ValueError(f"{arquivo}: linha {leitor.line_num} irregular")
            yield tuple(valor.strip() for valor in linha)


def dias_uteis(inicio, fim):
    """Conta dias de segunda a sexta em (início, fim]."""
    semanas, sobra = divmod((fim - inicio).days, 7)
    return semanas * 5 + sum(
        (inicio.weekday() + dia) % 7 < 5 for dia in range(1, sobra + 1)
    )


def classificar(eventos, referencia):
    revisoes = defaultdict(set)
    for numero, texto_data, tipo, etapa, pessoa in eventos:
        revisao, dia = int(numero), date.fromisoformat(texto_data)
        if revisao < 1 or dia > referencia:
            raise ValueError("Revisão ou data incompatível com o corte")
        if tipo == "abertura":
            if etapa or pessoa:
                raise ValueError("Abertura com campos inesperados")
        elif tipo not in {"aprovacao", "atribuicao"} or etapa not in ETAPAS or not pessoa:
            raise ValueError("Evento inválido")
        revisoes[revisao].add((dia, tipo, etapa, pessoa))
    atual = max(revisoes, default=0)
    if not atual or sorted(revisoes) != list(range(1, atual + 1)):
        raise ValueError("Histórico de revisões incompleto")

    anterior = None
    for numero in sorted(revisoes):
        linhas = revisoes[numero]
        aberturas = [e[0] for e in linhas if e[1] == "abertura"]
        if len(aberturas) != 1 or min(e[0] for e in linhas) < aberturas[0]:
            raise ValueError("Abertura ausente ou cronologia incompatível")
        inicio = aberturas[0]
        if anterior and inicio <= anterior:
            raise ValueError("Revisões sobrepostas ou sem ordem comprovável")
        anterior = max(e[0] for e in linhas)

    aprovadores = []
    linhas = revisoes[atual]
    for etapa in ETAPAS:
        aprovacoes = [(e[0], e[3]) for e in linhas if e[1:3] == ("aprovacao", etapa)]
        if not aprovacoes:
            posteriores = ETAPAS[ETAPAS.index(etapa) + 1:]
            if any(e[1] == "aprovacao" and e[2] in posteriores for e in linhas):
                raise ValueError("Aprovação posterior sem etapa anterior")
            responsaveis = {e[3] for e in linhas if e[1:3] == ("atribuicao", etapa)}
            if len(responsaveis) != 1:
                raise ValueError("Próxima ação sem atribuição inequívoca")
            return etapa, dias_uteis(inicio, referencia), next(iter(responsaveis)), aprovadores, atual
        if len(aprovacoes) != 1 or aprovacoes[0][0] < inicio:
            raise ValueError("Aprovação conflitante ou fora de sequência")
        inicio, pessoa = aprovacoes[0]
        aprovadores.append(pessoa)
    return None


def triar(pasta, referencia):
    ordens = defaultdict(set)
    eventos = defaultdict(list)
    for chave, contrato in ler(pasta, "ordens.csv", ("ordem", "contrato")):
        ordens[chave].add(contrato)
    for chave, *dados in ler(pasta, "eventos.csv", ("ordem", "revisao", "data", "tipo", "etapa", "pessoa")):
        eventos[chave].append(dados)
    grupos, revisoes = defaultdict(list), {}
    for chave in sorted(ordens.keys() | eventos.keys()):
        if not chave or len(ordens[chave]) != 1 or "" in ordens[chave]:
            revisoes[chave] = "Cadastro ausente ou conflitante"
            continue
        try:
            resultado = classificar(eventos[chave], referencia)
        except ValueError as erro:
            revisoes[chave] = str(erro)
            continue
        if resultado:
            etapa, idade, proximo, anteriores, revisao = resultado
            grupos[etapa].append((chave, revisao, idade, next(iter(ordens[chave])), proximo, ", ".join(anteriores) or "—"))
    return grupos, revisoes


def renderizar(grupos, revisoes, referencia):
    def celulas(valores):
        return "<tr>" + "".join(f"<td>{escape(str(v))}</td>" for v in valores) + "</tr>"

    cards = "".join(f"<div><strong>{len(grupos.get(e, ()))}</strong>{e}</div>" for e in ETAPAS)
    linhas = "".join(
        celulas((chave, f"{rev} · Reaberta" if rev > 1 else rev, etapa, idade, contrato, proximo, anteriores))
        for etapa in ETAPAS for chave, rev, idade, contrato, proximo, anteriores in grupos.get(etapa, ())
    )
    excecoes = "".join(celulas(par) for par in sorted(revisoes.items()))
    return f"""<!doctype html>
<html lang="pt-BR"><meta charset="utf-8"><title>Acompanhamento de ordens de compra</title>
<style>
body{{background:#eef3f7;color:#183043;font:16px system-ui;margin:0}}
main{{max-width:990px;margin:30px auto;background:white;padding:28px 34px;border-radius:14px}}
small{{color:#25636d}}h1{{margin:8px 0}}h2{{font-size:19px}}
aside{{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin:20px 0}}
aside div{{background:#e4f3f2;padding:14px;border-radius:8px}} strong{{display:block;font-size:25px}}
table{{width:100%;border-collapse:collapse}}th,td{{text-align:left;padding:9px;border-bottom:1px solid #d4e1e7}}
th{{background:#edf3f7}}footer{{margin-top:16px;color:#465e70;font-size:14px}}
</style>
<main><small>DEMONSTRAÇÃO · DADOS FICTÍCIOS · CORTE {referencia:%d/%m/%Y}</small>
<h1>Acompanhamento de ordens de compra</h1>
<aside>{cards}</aside><h2>Aguardando aprovação</h2>
<table><thead><tr><th>Ordem</th><th>Revisão</th><th>Etapa</th><th>Dias úteis</th>
<th>Resp. pelo contrato</th><th>Próxima ação</th><th>Aprovadores anteriores</th></tr></thead>
<tbody>{linhas}</tbody></table>
<h2>Em revisão</h2><table><thead><tr><th>Ordem</th><th>Motivo</th></tr></thead>
<tbody>{excecoes}</tbody></table>
<footer>A antiguidade conta desde a entrada na etapa, de segunda a sexta.</footer></main></html>
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dados", type=Path)
    parser.add_argument("saida", type=Path)
    parser.add_argument("--referencia", required=True, type=date.fromisoformat)
    args = parser.parse_args()
    try:
        grupos, revisoes = triar(args.dados, args.referencia)
        args.saida.write_text(renderizar(grupos, revisoes, args.referencia), encoding="utf-8")
    except (OSError, ValueError, csv.Error) as erro:
        parser.exit(1, f"Erro: {erro}\n")


if __name__ == "__main__":
    main()
