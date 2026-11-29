// REGRAS DE CATEGORIZAÇÃO E ORÇAMENTO
// Este arquivo é lido pelo site (index.html) E pelos scripts Python.
// Assim as regras ficam num lugar só. Para mudar algo, edite aqui.
//
// "palavras": se a descrição do extrato tiver uma dessas palavras, a transação
// entra nessa categoria. A ORDEM IMPORTA: a primeira regra que bater vence
// (por isso "MERCADO LIVRE" vem antes de "MERCADO").
// "orcamento": quanto você quer gastar por mês nessa categoria (R$).
// "fixo": conta que vem uma vez por mês (aluguel, assinatura). Não faz projeção.
window.REGRAS = {
  "categorias": [
    { "nome": "Renda",        "orcamento": 0,    "palavras": ["SALARIO", "PIX RECEBIDO", "RENDIMENTO"] },
    { "nome": "Assinaturas",  "orcamento": 100,  "fixo": true, "palavras": ["NETFLIX", "SPOTIFY", "AMAZON PRIME", "DISNEY", "YOUTUBE PREMIUM", "GLOBOPLAY"] },
    { "nome": "Compras",      "orcamento": 300,  "palavras": ["MERCADO LIVRE", "SHOPEE", "AMAZON", "MAGALU", "RENNER"] },
    { "nome": "Moradia",      "orcamento": 1400, "fixo": true, "palavras": ["ALUGUEL", "CONDOMINIO", "ENEL", "SABESP", "CLARO", "VIVO"] },
    { "nome": "Mercado",      "orcamento": 700,  "palavras": ["MERCADO", "SUPERMERC", "ATACADAO", "CARREFOUR", "ASSAI", "PADARIA", "HORTIFRUTI"] },
    { "nome": "Delivery",     "orcamento": 300,  "palavras": ["IFOOD", "RAPPI", "ZE DELIVERY"] },
    { "nome": "Transporte",   "orcamento": 350,  "palavras": ["UBER", "99APP", "POSTO", "BILHETE UNICO", "METRO"] },
    { "nome": "Saúde",        "orcamento": 300,  "palavras": ["DROGA", "FARMACIA", "SMARTFIT", "CONSULTA"] },
    { "nome": "Lazer",        "orcamento": 250,  "palavras": ["CINEMA", "BAR ", "SHOW", "STEAM", "INGRESSO"] },
    { "nome": "Educação",     "orcamento": 150,  "palavras": ["UDEMY", "ALURA", "LIVRARIA", "CURSO"] },
    { "nome": "Transferências","orcamento": 0,   "palavras": ["PIX ENVIADO", "TED"] }
  ]
};
