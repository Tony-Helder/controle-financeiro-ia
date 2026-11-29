"""
relatorio_mensal.py
AUTOMAÇÃO: lê o extrato, categoriza tudo sozinho e escreve um relatório.
Substitui a tarefa manual de copiar o extrato para uma planilha e
separar gasto por gasto.

Como rodar:
    python relatorio_mensal.py                      (usa o extrato de exemplo, último mês)
    python relatorio_mensal.py meu_extrato.csv      (usa o seu extrato)

Gera: relatorio.md
No GitHub, o arquivo .github/workflows/relatorio.yml roda este script sozinho todo mês.
"""
import sys
from pathlib import Path

from financas import EXTRATO_PADRAO, alertas, ler_extrato, meses_disponiveis, reais, resumo_do_mes, ORCAMENTO


def main():
    caminho = sys.argv[1] if len(sys.argv) > 1 else EXTRATO_PADRAO
    transacoes = ler_extrato(caminho)
    mes = meses_disponiveis(transacoes)[-1]
    r = resumo_do_mes(transacoes, mes)

    linhas = [
        f"# Relatório financeiro: {mes[5:]}/{mes[:4]}",
        "",
        f"- Entradas: **{reais(r['entradas'])}**",
        f"- Saídas: **{reais(r['saidas'])}**",
        f"- Saldo: **{reais(r['saldo'])}**",
        f"- {r['transacoes']} transações, {r['transacoes'] - r['sem_categoria']} categorizadas automaticamente",
        "",
        "## Alertas",
    ]
    lista = alertas(transacoes, mes)
    linhas += [f"- {'🔴' if n == 'CRÍTICO' else '🟡'} **{n}**: {t}" for n, t in lista] or ["- ✅ Nenhum alerta."]
    linhas += ["", "## Gastos por categoria", "", "| Categoria | Gasto | Orçamento |", "|---|---:|---:|"]
    for cat, valor in r["por_categoria"].items():
        limite = ORCAMENTO.get(cat, 0)
        linhas.append(f"| {cat} | {reais(valor)} | {reais(limite) if limite else '-'} |")

    texto = "\n".join(linhas) + "\n"
    (Path(__file__).parent / "relatorio.md").write_text(texto, encoding="utf-8")
    print(texto)


if __name__ == "__main__":
    main()
