# Como subir o FinIA para o GitHub

## 1. Baixe a pasta
Copie a pasta `controle-financeiro-ia` inteira para o seu computador. Ela tem uma pasta
escondida chamada `.github` (com a automação). Se você não vê, tudo bem, ela vai junto.
Teste: dê dois cliques em `index.html`.

## 2. Crie o repositório
1. https://github.com → **+** → **New repository**
2. Nome: `controle-financeiro-ia`
3. Descrição: `Controle financeiro com IA: categoriza o extrato sozinho, avisa antes de estourar o orçamento e responde perguntas com IA`
4. **Public**, sem marcar "Add a README file". **Create repository**.

## 3. Envie (terminal aberto DENTRO da pasta)
```bash
git init
git add .
git commit -m "Primeira versão do FinIA"
git branch -M main
git remote add origin https://github.com/aikzinho/controle-financeiro-ia.git
git push -u origin main
```
Use o terminal, não o upload pelo site: o upload pelo site costuma deixar a pasta `.github` de fora.

## 4. Coloque no ar (GitHub Pages)
**Settings** → **Pages** → **Deploy from a branch** → `main`, `/ (root)` → **Save**.
Link: https://aikzinho.github.io/controle-financeiro-ia/

## 5. Veja a automação funcionando
Aba **Actions** → **Relatório mensal** → **Run workflow**. Em ~1 minuto o GitHub roda o
Python sozinho e atualiza o `relatorio.md`. Depois disso, roda todo dia 1º.
Depois de rodar, use `git pull` antes do seu próximo `git push`.

## ⚠️ Nunca suba sua chave da API
A chave grátis do Gemini (`assistente_ia.py`) fica só na variável `GEMINI_API_KEY` do
terminal. Nunca cole a chave dentro de um arquivo do projeto.
Se um dia você guardar a chave num arquivo `.env`, ele já está no `.gitignore` e não vai
para o GitHub.

Antes de cada `git push`, confira com `git status` que nenhum arquivo com a chave
aparece na lista. Se vazar sem querer, apague a chave em
https://aistudio.google.com/apikey e crie outra.

Também não suba o extrato real do seu banco; use só o de exemplo.
