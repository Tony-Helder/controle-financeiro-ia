# 💰 FinIA: controle financeiro com IA

Você carrega o extrato do banco (.csv) e o projeto **separa cada gasto em uma categoria
sozinho**, mostra para onde o dinheiro está indo e **avisa antes de você estourar o
orçamento**. Tem também um assistente que responde perguntas como
*"quanto gastei com Uber em outubro?"*.

🔗 **Veja funcionando:** https://tony-helder.github.io/controle-financeiro-ia/

![Prévia do painel](preview.png)

## O problema

Controlar gastos dá trabalho: todo mês é preciso copiar o extrato para uma planilha,
classificar linha por linha e fazer contas. Quase todo mundo desiste, e só percebe que
gastou demais quando o mês já acabou.

Este projeto automatiza isso:

1. **Categoriza sozinho**: cada transação vira Mercado, Delivery, Transporte etc.
   a partir de palavras-chave (`regras.js`).
2. **Antecipa problemas**: no meio do mês ele projeta quanto você vai gastar no ritmo
   atual e avisa se vai passar do orçamento.
3. **Encontra coisas estranhas**: cobrança duplicada, assinatura nova que você não
   lembra de ter feito, gasto muito acima da sua média.
4. **Responde perguntas** em português, pelo assistente.

## Habilidades que o projeto mostra

Fiz este projeto para praticar as habilidades pedidas em vagas de estágio de dados,
automação e IA:

| Habilidade | Onde está no projeto |
|---|---|
| Dashboard que antecipa problemas | `index.html`: alertas com projeção do mês |
| Automação que tira tarefa manual | Categorização automática + `relatorio_mensal.py` |
| Automação rodando sozinha | `.github/workflows/relatorio.yml` (GitHub Actions gera o relatório todo mês) |
| Agente de IA | `assistente_ia.py`: a IA escolhe sozinha quais funções chamar para responder |
| Solução web | Site estático no GitHub Pages, funciona até no celular |
| Análise de dados | `financas.py`: médias, projeções, detecção de duplicidade |

## Como funciona

```
extrato.csv ──► regras.js (categorias + orçamento)
                    │
     ┌──────────────┼──────────────────────┐
     ▼              ▼                      ▼
 index.html    relatorio_mensal.py    assistente_ia.py
 (painel +     (relatório automático;  (agente com IA
  assistente)   roda no GitHub Actions)  Gemini grátis)
```

- **`regras.js`**: as regras de categoria e o orçamento de cada uma. O site e o Python
  leem o **mesmo** arquivo, então as regras ficam num lugar só.
- **`financas.py`**: a lógica de análise (categorizar, resumir o mês, gerar alertas).
- **`gerar_extrato.py`**: cria um extrato **fictício** de 6 meses, com alguns problemas
  colocados de propósito para os alertas encontrarem.

### Sobre o assistente
- **No site**, o assistente funciona sem IA paga: ele reconhece alguns tipos de pergunta
  (quanto gastei, maiores gastos, assinaturas, onde economizar, resumo).
- **No `assistente_ia.py`**, quem responde é um **agente de IA de verdade**: o
  **Google Gemini**, usando o **plano gratuito** da API. Ele recebe "ferramentas" (funções
  Python como `listar_transacoes` e `resumo_do_mes`), decide sozinho qual chamar e responde
  com base nos dados reais, sem inventar números. Ele também lembra das perguntas
  anteriores da conversa.

## Como rodar

**Site:** dê dois cliques em `index.html`. Para testar com seu extrato, clique em
"Carregar meu extrato". O CSV precisa ter as colunas `data;descricao;valor`.
O arquivo é lido só no navegador e nada é enviado para a internet.

**Relatório (Python 3, sem instalar nada):**
```bash
python relatorio_mensal.py                 # usa o extrato de exemplo
python relatorio_mensal.py meu_extrato.csv # usa o seu
```

**Agente de IA (grátis, com Google Gemini):**

1. Entre em https://aistudio.google.com/apikey com sua conta Google.
2. Clique em **Create API key** e copie a chave. O plano gratuito não pede cartão.
3. No terminal, dentro da pasta do projeto:
```bash
pip install -r requirements.txt
set GEMINI_API_KEY=sua-chave          # Windows (CMD)
# $env:GEMINI_API_KEY="sua-chave"     # Windows (PowerShell)
# export GEMINI_API_KEY=sua-chave     # Mac/Linux
python assistente_ia.py
```
A chave fica só nessa janela do terminal: ao fechar, ela some, e por isso nunca vai para o
GitHub. Repita o `set` cada vez que abrir um terminal novo.

Limites do plano grátis: há um número máximo de perguntas por minuto e por dia (veja os
seus em https://aistudio.google.com/rate-limit). Se passar, o programa avisa e é só esperar.
No plano grátis o Google pode usar as perguntas para melhorar os produtos dele, então use
o **extrato de exemplo**, não o seu extrato real.

## Como seria na nuvem (AWS)

Hoje tudo roda de graça no GitHub. Numa empresa, a mesma ideia ficaria assim na AWS:
- o site no **S3** (hospedagem de site estático);
- o `relatorio_mensal.py` como uma função **Lambda**, disparada todo mês pelo **EventBridge**;
- os extratos guardados no **S3**, e o relatório enviado por e-mail com o **SES**.

## Próximos passos
- Deixar o usuário mudar o orçamento direto na tela.
- Aprender categorias novas a partir das correções do usuário.
- Ligar o assistente do site ao agente de IA através de um pequeno servidor.

## Tecnologias
HTML, CSS e JavaScript · [Chart.js](https://www.chartjs.org/) · Python · GitHub Actions ·
GitHub Pages · Google Gemini API (plano gratuito)

## Autor
Feito por **Tony** ([@Tony-Helder](https://github.com/tony-helder)) como projeto de portfólio.
Os dados de exemplo são fictícios.
