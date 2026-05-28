from flask import Flask, request, jsonify, render_template
import requests
from bs4 import BeautifulSoup

app = Flask(__name__)

BASE_URL = "https://www.diariomunicipal.com.br/amm-mg"
SEARCH_URL = f"{BASE_URL}/pesquisar"
ENTIDADE = "760"
ORGAO = "1379"

session = requests.Session()
session.headers.update({"User-Agent": "Mozilla/5.0"})


def get_token():
    resp = session.get(SEARCH_URL, timeout=10)
    soup = BeautifulSoup(resp.text, "html.parser")
    inp = soup.find("input", {"name": "busca_avancada[_token]"})
    return inp["value"] if inp else ""


def buscar_pagina(params, pagina):
    p = dict(params)
    if pagina > 1:
        p["pagina"] = pagina
    resp = session.get(SEARCH_URL, params=p, timeout=10)
    soup = BeautifulSoup(resp.text, "html.parser")
    return soup


def total_paginas(soup):
    # Tenta encontrar paginação
    paginacao = soup.select(".pagination li a")
    numeros = []
    for a in paginacao:
        try:
            numeros.append(int(a.text.strip()))
        except ValueError:
            pass
    return max(numeros) if numeros else 1


def extrair_resultados(soup):
    resultados = []
    linhas = soup.select("#datatable tbody tr")
    for linha in linhas:
        links = linha.find_all("a")
        if len(links) < 2:
            continue
        href = links[0].get("href", "")
        if "/amm-mg/" not in href:
            continue
        codigo = href.split("/")[-1]
        titulo = links[1].text.strip()
        link = f"https://www.diariomunicipal.com.br/amm-mg/load/{codigo}"
        resultados.append({"titulo": titulo, "link": link})
    return resultados


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/buscar")
def buscar():
    palavras_raw = request.args.get("palavras", "")
    data_inicio = request.args.get("data_inicio", "")
    data_fim = request.args.get("data_fim", "")

    palavras = [p.strip() for p in palavras_raw.split(",") if p.strip()]
    todos_resultados = []

    token = get_token()

    for palavra in palavras:
        params = {
            "busca_avancada[entidadeUsuaria]": ENTIDADE,
            "busca_avancada[nome_orgao]": ORGAO,
            "busca_avancada[texto]": palavra,
            "busca_avancada[dataInicio]": data_inicio,
            "busca_avancada[dataFim]": data_fim,
            "busca_avancada[_token]": token,
        }

        # Busca primeira página para descobrir total
        soup = buscar_pagina(params, 1)
        num_paginas = total_paginas(soup)
        todos_resultados.extend(extrair_resultados(soup))

        # Busca páginas restantes
        for pagina in range(2, num_paginas + 1):
            soup = buscar_pagina(params, pagina)
            resultados_pagina = extrair_resultados(soup)
            if not resultados_pagina:
                break
            todos_resultados.extend(resultados_pagina)

    # Remove duplicatas mantendo ordem
    vistos = set()
    unicos = []
    for r in todos_resultados:
        if r["link"] not in vistos:
            vistos.add(r["link"])
            unicos.append(r)

    return jsonify({"resultados": unicos, "total": len(unicos)})


if __name__ == "__main__":
    app.run(debug=True)
