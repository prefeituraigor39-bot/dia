# Diário Oficial AMM-MG — Buscador

Busca completa no Diário Municipal da AMM-MG, com paginação automática (todos os resultados) e exportação CSV.

## Como rodar localmente

```bash
pip install -r requirements.txt
python app.py
```

Acesse: http://localhost:5000

## Como hospedar gratuitamente

### Opção 1 — Railway (recomendado)
1. Suba o código para um repositório GitHub
2. Acesse https://railway.app → "New Project" → "Deploy from GitHub repo"
3. Selecione o repositório → Deploy automático

### Opção 2 — Render
1. Suba para o GitHub
2. Acesse https://render.com → "New Web Service"
3. Conecte o repositório
4. Build command: `pip install -r requirements.txt`
5. Start command: `gunicorn app:app`

## Funcionalidades
- Busca por múltiplas palavras-chave (separadas por vírgula)
- Filtro por intervalo de datas
- **Paginação automática** — coleta todos os resultados, não só os 10 primeiros
- Exportação para CSV
- Interface web moderna
