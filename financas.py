"""
financas.py
As "regras do negócio" do projeto, em um lugar só.
Os outros scripts (relatorio_mensal.py e assistente_ia.py) importam daqui.

Funções principais:
- ler_extrato(caminho)       -> lista de transações já categorizadas
- resumo_do_mes(transacoes, "2026-11")
- alertas(transacoes, "2026-11")
"""
import calendar
import csv
import json
from collections import Counter, defaultdict
from datetime import date, datetime
from pathlib import Path

PASTA = Path(__file__).parent
EXTRATO_PADRAO = PASTA / "dados" / "extrato_exemplo.csv"


def ler_regras():
    """Lê o regras.js (o mesmo arquivo que o site usa)."""
    texto = (PASTA / "regras.js").read_text(encoding="utf-8")
    inicio = texto.index("{")
    fim = texto.rindex("}") + 1
    return json.loads(texto[inicio:fim])["categorias"]


REGRAS = ler_regras()
ORCAMENTO = {r["nome"]: r["orcamento"] for r in REGRAS}
REGRA_POR_NOME = {r["nome"]: r for r in REGRAS}


def categorizar(descricao):
    """Procura palavras-chave na descrição. A primeira regra que bater vence."""
    desc = descricao.upper()
    for regra in REGRAS:
        if any(p in desc for p in regra["palavras"]):
            return regra["nome"]
    return "Outros"


def numero_br(texto):
    """'1.234,56' -> 1234.56  (também aceita '1234.56')"""
    texto = texto.strip()
    if "," in texto:
        texto = texto.replace(".", "").replace(",", ".")
    return float(texto)


def ler_extrato(caminho=EXTRATO_PADRAO):
    with open(caminho, encoding="utf-8") as f:
        amostra = f.read(1024)
        f.seek(0)
        separador = ";" if amostra.count(";") > amostra.count(",") else ","
        transacoes = []
        for linha in csv.DictReader(f, delimiter=separador):
            data = datetime.strptime(linha["data"].strip(), "%d/%m/%Y").date()
            transacoes.append({
                "data": data,
                "mes": data.strftime("%Y-%m"),
                "descricao": linha["descricao"].strip(),
                "valor": numero_br(linha["valor"]),
                "categoria": categorizar(linha["descricao"]),
            })
    return sorted(transacoes, key=lambda t: t["data"])


def meses_disponiveis(transacoes):
    return sorted({t["mes"] for t in transacoes})


def gastos_por_categoria(transacoes, mes):
    """Total gasto (valor positivo) por categoria no mês. Não conta Renda nem Transferências."""
    soma = defaultdict(float)
    for t in transacoes:
        if t["mes"] == mes and t["valor"] < 0 and t["categoria"] not in ("Renda",):
            soma[t["categoria"]] += -t["valor"]
    return dict(sorted(soma.items(), key=lambda x: -x[1]))


def progresso_do_mes(transacoes, mes):
    """Quantos dias do mês já passaram no extrato (para fazer a projeção)."""
    ano, m = map(int, mes.split("-"))
    total_dias = calendar.monthrange(ano, m)[1]
    ultimo = max(t["data"] for t in transacoes)
    if ultimo.strftime("%Y-%m") == mes:
        return ultimo.day, total_dias
    return total_dias, total_dias


def resumo_do_mes(transacoes, mes):
    do_mes = [t for t in transacoes if t["mes"] == mes]
    entradas = sum(t["valor"] for t in do_mes if t["valor"] > 0)
    saidas = -sum(t["valor"] for t in do_mes if t["valor"] < 0)
    return {
        "mes": mes,
        "entradas": round(entradas, 2),
        "saidas": round(saidas, 2),
        "saldo": round(entradas - saidas, 2),
        "transacoes": len(do_mes),
        "sem_categoria": sum(1 for t in do_mes if t["categoria"] == "Outros"),
        "por_categoria": {k: round(v, 2) for k, v in gastos_por_categoria(transacoes, mes).items()},
    }


def alertas(transacoes, mes):
    """Procura problemas. Devolve uma lista de (nível, texto)."""
    lista = []
    dia, total_dias = progresso_do_mes(transacoes, mes)
    gastos = gastos_por_categoria(transacoes, mes)
    meses = meses_disponiveis(transacoes)
    anteriores = [m for m in meses if m < mes][-3:]

    # 1) Por categoria: estourou o orçamento? vai estourar? está fora do normal?
    for cat, gasto in gastos.items():
        regra = REGRA_POR_NOME.get(cat, {})
        limite = regra.get("orcamento", 0)
        # Conta fixa (aluguel, assinatura) não cresce durante o mês: não faz projeção
        projecao = gasto if regra.get("fixo") else gasto / dia * total_dias
        media = (sum(gastos_por_categoria(transacoes, m).get(cat, 0) for m in anteriores) / len(anteriores)) if anteriores else 0
        fora_do_normal = media and projecao > media * 1.5 and projecao - media > 100
        extra = f" Sua média é {reais(media)}/mês." if fora_do_normal else ""

        if limite and gasto > limite:
            lista.append(("CRÍTICO", f"{cat}: você já gastou {reais(gasto)} e o orçamento era {reais(limite)}.{extra}"))
        elif limite and projecao > limite:
            lista.append(("ATENÇÃO", f"{cat}: no ritmo atual o mês fecha em ~{reais(projecao)}, acima do orçamento de {reais(limite)}.{extra}"))
        elif fora_do_normal:
            lista.append(("ATENÇÃO", f"{cat}: o mês deve fechar em ~{reais(projecao)}, {projecao / media - 1:.0%} acima da sua média ({reais(media)}/mês)."))

    # 3) Assinatura nova (nunca apareceu antes)
    antigas = {t["descricao"] for t in transacoes if t["mes"] < mes and t["categoria"] == "Assinaturas"}
    for t in transacoes:
        if t["mes"] == mes and t["categoria"] == "Assinaturas" and t["descricao"] not in antigas:
            lista.append(("ATENÇÃO", f"Assinatura nova: {t['descricao']} ({reais(-t['valor'])}/mês). Foi você que assinou?"))

    # 4) Cobrança duplicada: mesma data, mesma descrição, mesmo valor
    contagem = Counter((t["data"], t["descricao"], t["valor"]) for t in transacoes if t["mes"] == mes and t["valor"] < 0)
    for (d, desc, valor), n in contagem.items():
        if n > 1:
            lista.append(("CRÍTICO", f"Possível cobrança duplicada: {desc}, {reais(-valor)}, {n}x em {d:%d/%m}."))

    return sorted(lista, key=lambda a: a[0] != "CRÍTICO")


def reais(valor):
    """5144.7 -> 'R$ 5.144,70'"""
    return "R$ " + f"{valor:,.2f}".replace(",", "_").replace(".", ",").replace("_", ".")
