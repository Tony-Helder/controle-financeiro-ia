"""
assistente_ia.py
AGENTE DE IA (grátis): você pergunta em português e a IA responde
consultando o seu extrato.

Qual IA? Google Gemini, pelo plano gratuito da API (Google AI Studio).

Como funciona:
A IA não lê o extrato inteiro. Ela recebe "ferramentas" (as funções
abaixo) e decide sozinha qual chamar para responder. Por exemplo, para
"quanto gastei com Uber em outubro?" ela chama
listar_transacoes(mes="2026-10", categoria="Transporte") e responde com
base no resultado. Isso é um agente.

Para rodar (passo a passo completo no README):
    1. Pegue uma chave grátis em https://aistudio.google.com/apikey
    2. pip install -r requirements.txt
    3. set GEMINI_API_KEY=sua-chave       (Windows, no CMD)
       $env:GEMINI_API_KEY="sua-chave"    (Windows, no PowerShell)
       export GEMINI_API_KEY=sua-chave    (Mac/Linux)
    4. python assistente_ia.py

NUNCA coloque a chave dentro do código nem suba ela para o GitHub.
Atenção: no plano grátis o Google pode usar suas perguntas para melhorar
os produtos dele. Por isso, use só o extrato de EXEMPLO, não o seu real.
"""
import json
import os

from google import genai
from google.genai import errors, types

import financas

# Modelo grátis. Se o Google trocar o nome, mude aqui ou defina GEMINI_MODEL.
MODELO = os.environ.get("GEMINI_MODEL", "gemini-3.5-flash")

transacoes = financas.ler_extrato()


# ---------- Ferramentas que a IA pode usar ----------
# O Gemini lê o nome, a explicação (docstring) e os tipos de cada função
# para saber quando e como chamar.

def meses_disponiveis() -> list[str]:
    """Lista os meses que existem no extrato, no formato AAAA-MM."""
    return financas.meses_disponiveis(transacoes)


def resumo_do_mes(mes: str) -> str:
    """Entradas, saídas, saldo e gasto por categoria de um mês.

    Args:
        mes: Mês no formato AAAA-MM, por exemplo 2026-11.
    """
    return json.dumps(financas.resumo_do_mes(transacoes, mes), ensure_ascii=False)


def listar_transacoes(mes: str, categoria: str = "") -> str:
    """Lista as transações de um mês, opcionalmente só de uma categoria.

    Args:
        mes: Mês no formato AAAA-MM.
        categoria: Nome da categoria (ex.: Delivery, Mercado, Transporte). Vazio = todas.
    """
    lista = [
        {"data": t["data"].isoformat(), "descricao": t["descricao"], "valor": t["valor"], "categoria": t["categoria"]}
        for t in transacoes
        if t["mes"] == mes and (not categoria or t["categoria"].lower() == categoria.lower())
    ]
    return json.dumps(lista, ensure_ascii=False)


def alertas_do_mes(mes: str) -> str:
    """Alertas automáticos do mês: orçamento estourado, gasto fora do normal, assinatura nova, cobrança duplicada.

    Args:
        mes: Mês no formato AAAA-MM.
    """
    return json.dumps(financas.alertas(transacoes, mes), ensure_ascii=False)


def orcamentos() -> str:
    """Orçamento mensal (R$) definido para cada categoria."""
    return json.dumps(financas.ORCAMENTO, ensure_ascii=False)


SISTEMA = f"""Você é um assistente de finanças pessoais que fala português do Brasil.
Use sempre as ferramentas para consultar o extrato; nunca invente números.
Hoje é {max(t['data'] for t in transacoes):%d/%m/%Y} (último dia do extrato).
Seja direto: até 5 frases, valores no formato R$ 1.234,56.
Quando fizer sentido, termine com uma dica prática de economia."""


def criar_conversa(cliente):
    """Cria um chat que lembra das perguntas anteriores e chama as ferramentas sozinho."""
    return cliente.chats.create(
        model=MODELO,
        config=types.GenerateContentConfig(
            system_instruction=SISTEMA,
            tools=[meses_disponiveis, resumo_do_mes, listar_transacoes, alertas_do_mes, orcamentos],
        ),
    )


def main():
    if not os.environ.get("GEMINI_API_KEY"):
        print("Falta a chave. Pegue uma grátis em https://aistudio.google.com/apikey")
        print("e defina a variável GEMINI_API_KEY (veja o topo deste arquivo).")
        return

    cliente = genai.Client()  # lê a chave da variável GEMINI_API_KEY
    conversa = criar_conversa(cliente)
    print(f"Assistente financeiro com IA ({MODELO}). Pergunte algo (ou 'sair').")
    print("Exemplos: 'quanto gastei com delivery em novembro?', 'onde posso economizar?'\n")

    while True:
        pergunta = input("Você: ").strip()
        if pergunta.lower() in ("sair", "exit", ""):
            break
        try:
            resposta = conversa.send_message(pergunta)
            print("\nAssistente:", resposta.text or "(sem resposta)", "\n")
        except errors.ClientError as e:
            if e.code == 429:
                print("Limite do plano grátis atingido. Espere um minuto e tente de novo.\n")
            elif e.code in (400, 401, 403):
                print(f"Chave inválida ou modelo indisponível ({e.code}): {e.message}")
                break
            elif e.code == 404:
                print(f"Modelo '{MODELO}' não encontrado. Defina GEMINI_MODEL com outro nome.")
                break
            else:
                print(f"Erro ({e.code}): {e.message}\n")
        except errors.ServerError:
            print("O servidor do Gemini está instável. Tente de novo em instantes.\n")


if __name__ == "__main__":
    main()
