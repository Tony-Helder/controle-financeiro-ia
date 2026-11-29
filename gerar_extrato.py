"""
gerar_extrato.py
Cria um extrato bancário FICTÍCIO de 6 meses, no formato que os bancos
costumam exportar (data;descrição;valor).

Alguns "problemas" foram colocados de propósito para o painel encontrar:
- gastos com delivery e Uber subindo muito em novembro;
- uma assinatura nova que começou em novembro;
- uma compra cobrada duas vezes.

Como rodar:  python gerar_extrato.py
Gera:        dados/extrato_exemplo.csv e dados/exemplo.js
"""
import json
import random
from datetime import date, timedelta
from pathlib import Path

random.seed(42)
INICIO = date(2026, 6, 1)
FIM = date(2026, 11, 28)
PASTA = Path(__file__).parent / "dados"

linhas = []


def add(dia, descricao, valor):
    linhas.append((dia, descricao, round(valor, 2)))


def dias_do_mes(ano, mes):
    d = date(ano, mes, 1)
    while d.month == mes and d <= FIM:
        yield d
        d += timedelta(days=1)


meses = [(2026, m) for m in range(6, 12)]
for ano, mes in meses:
    novembro = mes == 11
    dias = list(dias_do_mes(ano, mes))

    # Contas fixas
    add(date(ano, mes, 5), "SALARIO EMPRESA XYZ LTDA", 3800.00)
    add(date(ano, mes, 6), "PIX ENVIADO ALUGUEL - JOAO PROPRIETARIO", -1100.00)
    add(date(ano, mes, 10), "DEBITO AUTOMATICO ENEL ENERGIA", -random.uniform(95, 140))
    add(date(ano, mes, 12), "DEBITO AUTOMATICO CLARO INTERNET", -99.90)
    add(date(ano, mes, 8), "COMPRA CARTAO NETFLIX.COM", -44.90)
    add(date(ano, mes, 15), "COMPRA CARTAO SPOTIFY", -21.90)
    add(date(ano, mes, 3), "COMPRA CARTAO SMARTFIT MENSALIDADE", -119.90)
    if novembro:
        add(date(ano, mes, 9), "COMPRA CARTAO DISNEY PLUS", -43.90)  # assinatura nova
    if mes in (7, 10):
        add(date(ano, mes, 20), "PIX RECEBIDO FREELA SITE", 600.00)

    for d in dias:
        # Mercado: ~2 vezes por semana
        if random.random() < 0.28:
            loja = random.choice(["SUPERMERCADO DIA", "ASSAI ATACADISTA", "CARREFOUR", "PADARIA PAO QUENTE", "HORTIFRUTI DO BAIRRO"])
            add(d, f"COMPRA CARTAO {loja}", -random.uniform(20, 110))
        # Delivery: muito mais frequente em novembro
        if random.random() < (0.40 if novembro else 0.10):
            add(d, f"COMPRA CARTAO IFOOD *{random.choice(['BURGER', 'PIZZARIA', 'SUSHI', 'MARMITA'])}", -random.uniform(28, 75))
        # Transporte
        if random.random() < (0.40 if novembro else 0.18):
            add(d, "COMPRA CARTAO UBER *TRIP", -random.uniform(12, 38))
        if d.day == 2:
            add(d, "RECARGA BILHETE UNICO SPTRANS", -120.00)
        # Lazer, saúde, compras de vez em quando
        if random.random() < 0.06:
            add(d, f"COMPRA CARTAO {random.choice(['CINEMARK CINEMA', 'BAR DO ZE', 'STEAM GAMES'])}", -random.uniform(30, 120))
        if random.random() < 0.05:
            add(d, "COMPRA CARTAO DROGASIL FARMACIA", -random.uniform(18, 90))
        if random.random() < 0.03:
            add(d, f"COMPRA CARTAO {random.choice(['SHOPEE', 'MERCADO LIVRE', 'AMAZON MARKETPLACE'])}", -random.uniform(40, 180))
        if random.random() < 0.04:
            add(d, f"PIX ENVIADO {random.choice(['MARIA SILVA', 'CARLOS SOUZA', 'ANA LIMA'])}", -random.uniform(20, 150))

    if mes == 8:
        add(date(ano, mes, 14), "COMPRA CARTAO UDEMY CURSO PYTHON", -27.90)

# Compra cobrada duas vezes (mesmo dia, mesma loja, mesmo valor)
add(date(2026, 11, 18), "COMPRA CARTAO SHOPEE", -149.90)
add(date(2026, 11, 18), "COMPRA CARTAO SHOPEE", -149.90)

linhas.sort()
PASTA.mkdir(exist_ok=True)


def br(valor):
    return f"{valor:.2f}".replace(".", ",")


texto = "data;descricao;valor\n" + "".join(
    f"{d.strftime('%d/%m/%Y')};{desc};{br(v)}\n" for d, desc, v in linhas)
(PASTA / "extrato_exemplo.csv").write_text(texto, encoding="utf-8")

# Mesmo conteúdo para o site abrir com dois cliques (sem servidor)
(PASTA / "exemplo.js").write_text(
    "// Gerado por gerar_extrato.py\nwindow.EXTRATO_EXEMPLO = " + json.dumps(texto, ensure_ascii=False) + ";\n",
    encoding="utf-8")

print(f"{len(linhas)} transações geradas em {PASTA}/extrato_exemplo.csv")
