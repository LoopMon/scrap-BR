"""
scraper.py — Web Scraping: notícias, cotações e clima
Uso: python scraper.py [--fonte g1|agencia_brasil|ambas] [--output resultado.json]

Dependências:
    pip install requests beautifulsoup4
"""

import json
import logging
import argparse
import requests
from datetime import datetime
from pathlib import Path
from bs4 import BeautifulSoup

# ── Configuração ──────────────────────────────────────────────────────────────

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0 Safari/537.36"
    )
}

TIMEOUT = 10  # segundos

# ── Logging ───────────────────────────────────────────────────────────────────

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger("scraper")

# ── Helpers ───────────────────────────────────────────────────────────────────


def get_html(url: str) -> BeautifulSoup | None:
    """Faz a requisição e retorna um objeto BeautifulSoup ou None em caso de erro."""
    try:
        response = requests.get(url, headers=HEADERS, timeout=TIMEOUT)
        response.raise_for_status()
        return BeautifulSoup(response.text, "html.parser")
    except requests.RequestException as e:
        logger.error(f"Falha ao acessar {url}: {e}")
        return None


def get_json(url: str) -> dict | list | None:
    """Faz uma requisição e retorna JSON ou None em caso de erro."""
    try:
        response = requests.get(url, headers=HEADERS, timeout=TIMEOUT)
        response.raise_for_status()
        return response.json()
    except requests.RequestException as e:
        logger.error(f"Falha ao acessar {url}: {e}")
        return None


# ── Scrapers ──────────────────────────────────────────────────────────────────


def scrape_g1(limit: int = 10) -> list[dict]:
    """Extrai manchetes do G1 (Globo)."""
    logger.info("Buscando manchetes do G1…")
    soup = get_html("https://g1.globo.com/")
    if not soup:
        return []

    headlines = []
    # G1 usa a classe 'feed-post-body' nos blocos de notícia
    cards = soup.find_all("div", class_="feed-post-body", limit=limit)

    for card in cards:
        title_tag = card.find(["h2", "a"])
        link_tag = card.find("a", href=True)
        summary_tag = card.find("p")

        title = title_tag.get_text(strip=True) if title_tag else None
        link = link_tag["href"] if link_tag else None
        summary = summary_tag.get_text(strip=True) if summary_tag else None

        if title:
            headlines.append({"titulo": title, "resumo": summary, "link": link})

    logger.info(f"  → {len(headlines)} manchetes encontradas no G1")
    return headlines


def scrape_agencia_brasil(limit: int = 10) -> list[dict]:
    """Extrai manchetes da Agência Brasil (EBC) — fonte pública e estável."""
    logger.info("Buscando manchetes da Agência Brasil…")
    soup = get_html("https://agenciabrasil.ebc.com.br/")
    if not soup:
        return []

    headlines = []
    cards = soup.find_all("article", limit=limit * 2)  # busca mais para filtrar vazios

    for card in cards:
        title_tag = card.find(["h2", "h3"])
        link_tag = card.find("a", href=True)
        summary_tag = card.find("p")

        title = title_tag.get_text(strip=True) if title_tag else None
        link = link_tag["href"] if link_tag else None
        summary = summary_tag.get_text(strip=True) if summary_tag else None

        if title:
            headlines.append({"titulo": title, "resumo": summary, "link": link})

        if len(headlines) >= limit:
            break

    logger.info(f"  → {len(headlines)} manchetes encontradas na Agência Brasil")
    return headlines


def scrape_cotacoes() -> dict:
    """
    Busca cotações de USD, EUR e BTC em relação ao BRL.
    Fonte: AwesomeAPI (gratuita, sem autenticação).
    """
    logger.info("Buscando cotações (USD, EUR, BTC)…")
    url = "https://economia.awesomeapi.com.br/json/last/USD-BRL,EUR-BRL,BTC-BRL"
    data = get_json(url)
    if not data:
        return {}

    cotacoes = {}
    mapa = {"USDBRL": "Dólar (USD)", "EURBRL": "Euro (EUR)", "BTCBRL": "Bitcoin (BTC)"}

    for chave, nome in mapa.items():
        if chave in data:
            item = data[chave]
            cotacoes[nome] = {
                "compra": float(item.get("bid", 0)),
                "venda": float(item.get("ask", 0)),
                "variacao": item.get("pctChange", "N/A"),
                "atualizacao": item.get("create_date", "N/A"),
            }

    logger.info(f"  → {len(cotacoes)} cotações obtidas")
    return cotacoes


def scrape_clima(cidade: str = "São Paulo", sigla: str = "SP") -> dict:
    """
    Busca previsão do tempo via API do CPTEC/INPE (gratuita, sem chave).
    Retorna dados de hoje e amanhã.
    """
    logger.info(f"Buscando clima para {cidade}…")

    # 1. Encontra o código da cidade
    busca = get_json(
        f"http://servicos.cptec.inpe.br/XML/listaCidades?city={cidade}&output=JSON"
    )
    if not busca or not isinstance(busca, list):
        logger.warning("  Cidade não encontrada na API do INPE.")
        return {}

    cidade_info = busca[0]
    codigo = cidade_info.get("id")
    nome = cidade_info.get("nome", cidade)
    uf = cidade_info.get("uf", sigla)

    # 2. Busca previsão
    previsao = get_json(
        f"http://servicos.cptec.inpe.br/XML/cidade/{codigo}/previsao.json"
    )
    if not previsao:
        return {}

    dias = previsao.get("previsao", [])[:2]  # hoje + amanhã

    return {
        "cidade": f"{nome} - {uf}",
        "previsao": [
            {
                "data": dia.get("dia"),
                "tempo": dia.get("descricao", "N/A"),
                "min_°C": dia.get("minima"),
                "max_°C": dia.get("maxima"),
                "chuva_%": dia.get("iuv"),
            }
            for dia in dias
        ],
    }


# ── Salvamento ────────────────────────────────────────────────────────────────


def salvar_json(dados: dict, caminho: Path) -> None:
    caminho.parent.mkdir(parents=True, exist_ok=True)
    with open(caminho, "w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False, indent=2)
    logger.info(f"Resultado salvo em: {caminho}")


# ── CLI ───────────────────────────────────────────────────────────────────────


def parse_args():
    parser = argparse.ArgumentParser(
        description="Web Scraper: notícias, cotações e clima."
    )
    parser.add_argument(
        "--fonte",
        choices=["g1", "agencia_brasil", "ambas"],
        default="agencia_brasil",
        help="Portal de notícias a usar (padrão: agencia_brasil)",
    )
    parser.add_argument(
        "--limite",
        type=int,
        default=10,
        help="Número máximo de manchetes (padrão: 10)",
    )
    parser.add_argument(
        "--cidade",
        default="São Paulo",
        help="Cidade para previsão do tempo (padrão: São Paulo)",
    )
    parser.add_argument(
        "--output",
        default="resultado.json",
        help="Arquivo de saída (padrão: resultado.json)",
    )
    return parser.parse_args()


def main():
    args = parse_args()

    resultado = {
        "gerado_em": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "noticias": {},
        "cotacoes": {},
        "clima": {},
    }

    # ── Notícias ─────────────────────────────────────────────────────────────
    if args.fonte in ("g1", "ambas"):
        resultado["noticias"]["g1"] = scrape_g1(args.limite)

    if args.fonte in ("agencia_brasil", "ambas"):
        resultado["noticias"]["agencia_brasil"] = scrape_agencia_brasil(args.limite)

    # ── Cotações ─────────────────────────────────────────────────────────────
    resultado["cotacoes"] = scrape_cotacoes()

    # ── Clima ─────────────────────────────────────────────────────────────────
    resultado["clima"] = scrape_clima(args.cidade)

    # ── Salvar ────────────────────────────────────────────────────────────────
    salvar_json(resultado, Path(args.output))

    # ── Preview no terminal ───────────────────────────────────────────────────
    print("\n" + "─" * 55)
    print("PREVIEW DO RESULTADO")
    print("─" * 55)

    for fonte, manchetes in resultado["noticias"].items():
        print(f"\n📰 {fonte.upper()} ({len(manchetes)} manchetes):")
        for i, m in enumerate(manchetes[:3], 1):
            print(f"  {i}. {m['titulo']}")
        if len(manchetes) > 3:
            print(f"     … e mais {len(manchetes) - 3} manchetes no JSON")

    print("\n💱 COTAÇÕES:")
    for nome, valores in resultado["cotacoes"].items():
        print(
            f"  {nome}: R$ {valores['compra']:.2f} (compra) | variação: {valores['variacao']}%"
        )

    if resultado["clima"].get("previsao"):
        print(f"\n🌤️  CLIMA — {resultado['clima']['cidade']}:")
        for dia in resultado["clima"]["previsao"]:
            print(
                f"  {dia['data']}: {dia['tempo']} | {dia['min_°C']}°C – {dia['max_°C']}°C"
            )

    print("─" * 55)
    print(f"✅ JSON completo salvo em: {args.output}\n")


if __name__ == "__main__":
    main()
