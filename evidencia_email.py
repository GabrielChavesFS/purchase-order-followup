"""Gera evidência HTML local com dados integralmente fictícios."""
from datetime import date, timedelta
from html import escape
from pathlib import Path

STYLE = """
body{margin:0;background:#f4f6f8;color:#222;font:16px Calibri,Arial,sans-serif}
main{max-width:1080px;margin:24px auto;background:#fff;padding:24px;border:1px solid #d9dde3}
h1{font-size:25px;margin:0;background:#0b2e68;color:#fff;padding:14px 18px}
h2{font-size:20px;color:#1f4e78;margin:22px 0 9px}
table{border-collapse:collapse;width:100%;font-size:14px;margin:10px 0 15px}
th,td{border:1px solid #d9dde3;padding:6px 8px;text-align:left}
th{background:#1f4e78;color:white} tr:nth-child(even) td{background:#f4f6f8}
.cards{display:flex;gap:12px;margin:12px 0}.cards div{flex:1;background:#eaf2f8;padding:12px;text-align:center;color:#243447}
.cards strong{display:block;font-size:21px;color:#0b2e68;margin-top:5px}
small,.note{color:#566573}.good{color:#196f3d}.bad{color:#943126}
footer{border-top:2px solid #3478c7;margin-top:22px;padding-top:12px;color:#566573}
"""

def tabela(colunas, linhas):
    cab = "".join(f"<th>{escape(c)}</th>" for c in colunas)
    corpo = "".join(
        "<tr>" + "".join(f"<td>{escape(str(c))}</td>" for c in linha) + "</tr>"
        for linha in linhas
    )
    return f"<table><thead><tr>{cab}</tr></thead><tbody>{corpo}</tbody></table>"

def cards(pares):
    return '<div class="cards">' + "".join(
        f"<div>{escape(t)}<strong>{escape(str(v))}</strong></div>" for t, v in pares
    ) + "</div>"

def pagina(titulo, conteudo, faixa=True):
    cab = f"<h1>{escape(titulo)}</h1>" if faixa else ""
    return f"""<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8"><title>{escape(titulo)}</title>
<style>{STYLE}</style></head><body><main>{cab}{conteudo}
<footer><small>Dados fictícios · Exemplo demonstrativo</small><br>
Atenciosamente,<br><strong>Equipe de Operações</strong><br>Administração de Contratos</footer>
</main></body></html>
"""

def data(dia):
    return dia.strftime("%d/%m/%Y")

from dataclasses import dataclass
from statistics import mean

ATUAL = date(2026, 12, 14)
ANTERIOR = ATUAL - timedelta(days=7)
GRUPOS = (
    (4132, "Joana Avelar Porto", "Montagem industrial"),
    (4197, "Mateus Vieira Assunção", "Manutenção elétrica"),
    (4251, "Elisa Rocha Travassos", "Logística de campo"),
    (4368, "André Pinto Ferraz", "Suprimentos técnicos"),
    (4476, "Nádia Lopes Trindade", "Implantação de redes"),
    (4593, "Caio Sampaio Diniz", "Obras e instalações"),
)

@dataclass(frozen=True)
class Ordem:
    numero: int
    grupo: tuple
    emissao: date
    valor: int
    compras: date
    gerencia: date
    diretoria: date

def registros():
    ordens = []
    for i in range(246):
        emissao = date(2025, 1, 5) + timedelta(days=(i * 13) % 704)
        grupo = GRUPOS[(i * 5 + i // 6) % len(GRUPOS)]
        compras = emissao + timedelta(days=2 + i % 6)
        if i % 6 in (0, 1):
            gerencia = ATUAL + timedelta(days=2+i%4) if i%6==0 else ANTERIOR + timedelta(days=1+i%5)
            gerencia = max(compras, gerencia)
            diretoria = gerencia + timedelta(days=6 + i%9)
        else:
            gerencia = compras + timedelta(days=3 + i%16)
            diretoria = ATUAL + timedelta(days=2+i%4) if i%6==2 else gerencia + timedelta(days=3+i%13)
            diretoria = max(gerencia, diretoria)
        ordens.append(Ordem(58340+i, grupo, emissao, 2950+(i*479)%38100, compras, gerencia, diretoria))
    return ordens

def etapa(o, corte):
    if o.emissao > corte or o.diretoria <= corte:
        return None
    if o.compras > corte:
        return "Compras"
    return "Gerência" if o.gerencia > corte else "Diretoria"

def pendencias(ordens, corte):
    # Estoque fictício elegível: em aberto após Compras, com carência de dois dias.
    return [o for o in ordens if etapa(o,corte) in ("Gerência","Diretoria")
            and (corte-o.compras).days > 2]

def decimal(v):
    return f"{v:,.2f}".translate(str.maketrans(".,",",."))

def moeda(v):
    return f"R$ {decimal(v)}"

def duracao(valores):
    valores = list(valores)
    return f"{decimal(mean(valores))} dias" if valores else "—"

def resumo(ordens, pendentes):
    quantidade = len(ordens)
    em_aberto = [o for o in ordens if o in pendentes]
    pct = 100*len(em_aberto)/quantidade if quantidade else 0
    return quantidade, len(em_aberto), f"{decimal(pct)}%", moeda(sum(o.valor for o in em_aberto))

def delta(a, b):
    return f"{b-a:+d}" if a != b else "Não houve"

def ranking(titulo, atual, anterior, corte, papel):
    grupos = []
    for chave in GRUPOS:
        itens = [o for o in atual if o.grupo == chave]
        if itens:
            prev = sum(o.grupo == chave for o in anterior)
            grupos.append((chave, itens, prev))
    grupos.sort(key=lambda g: (-len(g[1]), -sum(o.valor for o in g[1]), g[0][0]))
    linhas = [
        (pos, grupo[0], grupo[1 if papel=="Gerente" else 2],
         f"{len(itens)} · Anterior: {prev} · {delta(prev,len(itens))}",
         moeda(sum(o.valor for o in itens)),
         duracao((corte-o.emissao).days for o in itens), data(min(o.emissao for o in itens)))
        for pos,(grupo,itens,prev) in enumerate(grupos,1)
    ]
    html = tabela(("Pos.","CO",papel,"OCs","Valor total","Média de dias","Emissão mais antiga"),linhas)
    for _, itens, prev in grupos:
        atual_n=len(itens)
        label=escape(f"{atual_n} · Anterior: {prev} · {delta(prev,atual_n)}")
        classe="bad" if atual_n>prev else "good" if atual_n<prev else ""
        html=html.replace(f"<td>{label}</td>",f"<td><strong class='{classe}'>{atual_n}</strong><br>"
                          f"<small>Anterior: {prev}</small><br><span class='{classe}'>{delta(prev,atual_n)}</span></td>")
    return f"<h2>{titulo}</h2>"+html

def gerar():
    ordens = [o for o in registros() if o.emissao <= ATUAL]
    pend = pendencias(ordens, ATUAL)
    prev = pendencias(ordens, ANTERIOR)
    fechadas = [o for o in ordens if o.diretoria <= ATUAL]
    colunas = ("OCs analisadas","OCs não autorizadas","% não autorizado","Valor não autorizado")
    anual = [(ano,*resumo([o for o in ordens if o.emissao.year==ano],pend)) for ano in (ATUAL.year - 1, ATUAL.year)]
    trimestre = [(ATUAL.year,f"{t}º trimestre",*resumo([o for o in ordens if o.emissao.year==ATUAL.year
                 and (o.emissao.month-1)//3+1==t],pend)) for t in range(1,5)]
    tempos = (
        ("Idade média das não autorizadas",duracao((ATUAL-o.emissao).days for o in pend)),
        ("Compras → Gerência",duracao((o.gerencia-o.compras).days for o in fechadas)),
        ("Gerência → Diretoria",duracao((o.diretoria-o.gerencia).days for o in fechadas)),
        ("Tempo total de aprovação",duracao((o.diretoria-o.compras).days for o in fechadas)),
    )
    corpo = (
        f"<p class='note'>Atualização: {data(ATUAL)} às 10:00</p>"
        "<p>Prezados, boa tarde.</p><p>Segue o acompanhamento semanal das ordens ainda não autorizadas. "
        "Solicitamos a atuação conjunta das áreas para regularizar os registros.</p>"
        "<h2>Resumo anual</h2>"+tabela(("Ano",*colunas),anual)
        +f"<h2>Resumo trimestral de {ATUAL.year}</h2>"+tabela(("Ano","Trimestre",*colunas),trimestre)
        +"<p class='note'>Períodos pela emissão da OC, com sua situação no corte. "
        "Não autorizadas são as pendências elegíveis à notificação. Trimestres sem registros têm zero.</p>"
        +"<h2>Indicadores de tempo</h2>"+cards(tempos)
        +"<h2>Comparativo semanal de pendências</h2>"
        f"<p>Semana anterior: {data(ANTERIOR)} · Atual: {data(ATUAL)}</p>"
    )
    comparativo=[]
    for nome,papel in (("Gerência","Gerente"),("Diretoria","Departamento")):
        atual=[o for o in pend if etapa(o,ATUAL)==nome]
        anterior=[o for o in prev if etapa(o,ANTERIOR)==nome]
        comparativo.append((nome,len(anterior),len(atual),delta(len(anterior),len(atual))))
    tabela_semanal = tabela(("Etapa","Semana anterior","Atual","Variação"),comparativo)
    for _, a, b, variacao in comparativo:
        cor = "bad" if b > a else "good" if b < a else "note"
        texto = escape(variacao)
        tabela_semanal = tabela_semanal.replace(
            f"<td>{texto}</td>", f"<td><strong class='{cor}'>{texto}</strong></td>"
        )
    corpo += tabela_semanal
    for nome,papel,rotulo in (("Gerência","Gerente","gerência"),("Diretoria","Departamento","diretoria")):
        corpo+=ranking(f"Ranking de COs com OCs não autorizadas pela {rotulo}",
                       [o for o in pend if etapa(o,ATUAL)==nome],
                       [o for o in prev if etapa(o,ANTERIOR)==nome], ATUAL,papel)
    corpo+=(f"<p>A relação detalhada contém {len(pend)} OCs não autorizadas e, na operação, "
            "é anexada para conferência e tratamento.</p>"
            "<p class='note'>Mensagem gerada automaticamente. Em caso de divergência, procure o suporte de sistemas.</p>")
    return pagina("Pendências de aprovação de Ordens de Compra",corpo)

if __name__ == "__main__":
    Path("exemplos/acompanhamento.html").write_text(gerar(), encoding="utf-8")
