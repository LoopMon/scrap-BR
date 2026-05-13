# 🕸️ ScrapBR 

Script Python que coleta automaticamente **manchetes de notícias**, **cotações financeiras** e **previsão do tempo**, salvando tudo em um arquivo JSON estruturado.

---

## ✨ Funcionalidades

- 📰 Extrai manchetes de portais brasileiros (G1 e Agência Brasil)
- 💱 Busca cotações de Dólar, Euro e Bitcoin em tempo real
- 🌤️ Consulta previsão do tempo para qualquer cidade do Brasil
- 💾 Salva todos os dados em um `.json` organizado
- 🖥️ Exibe um preview formatado direto no terminal

---

## 🛠️ Tecnologias

| Biblioteca       | Uso                                      |
|------------------|------------------------------------------|
| `requests`       | Requisições HTTP para páginas e APIs     |
| `beautifulsoup4` | Parsing e extração de conteúdo HTML      |
| `json`           | Serialização e salvamento dos dados      |
| `argparse`       | Interface de linha de comando            |

### APIs utilizadas (gratuitas, sem autenticação)

| Fonte              | Dados                        |
|--------------------|------------------------------|
| G1 / Globo         | Manchetes e resumos          |
| Agência Brasil     | Manchetes e resumos          |
| AwesomeAPI         | Cotações USD, EUR e BTC      |
| CPTEC / INPE       | Previsão do tempo            |

---

## 🚀 Como usar

### 1. Clone o repositório

```bash
git clone https://github.com/seu-usuario/web-scraper.git
cd web-scraper
```

### 2. Criar ambiente 

```bash
py -m venv venv
source ./venv/Scripts/active
```

### 3. Instale as dependências

```bash
pip install requests beautifulsoup4
```

### 4. Execute

```bash
# Padrão: Agência Brasil + cotações + clima em São Paulo
python scraper.py

# Usar o G1 como fonte de notícias
python scraper.py --fonte g1

# Ambas as fontes com 15 manchetes
python scraper.py --fonte ambas --limite 15

# Definir cidade e arquivo de saída
python scraper.py --cidade "Curitiba" --output dados_curitiba.json
```

### Argumentos disponíveis

| Argumento   | Padrão            | Descrição                                       |
|-------------|-------------------|-------------------------------------------------|
| `--fonte`   | `agencia_brasil`  | Portal de notícias: `g1`, `agencia_brasil`, `ambas` |
| `--limite`  | `10`              | Número máximo de manchetes por fonte            |
| `--cidade`  | `São Paulo`       | Cidade para previsão do tempo                   |
| `--output`  | `resultado.json`  | Caminho do arquivo JSON de saída                |

---

## 📋 Exemplo de saída

### Terminal

```
───────────────────────────────────────────────────────
PREVIEW DO RESULTADO
───────────────────────────────────────────────────────

📰 AGENCIA_BRASIL (10 manchetes):
  1. Governo anuncia novo pacote de medidas econômicas
  2. Brasil registra queda no desemprego no primeiro trimestre
  3. Congresso aprova projeto de lei sobre segurança digital
     … e mais 7 manchetes no JSON

💱 COTAÇÕES:
  Dólar (USD): R$ 5.12 (compra) | variação: -0.30%
  Euro (EUR):  R$ 5.58 (compra) | variação: +0.12%
  Bitcoin (BTC): R$ 342.150,00  | variação: +1.85%

🌤️  CLIMA — São Paulo - SP:
  2025-05-13: Parcialmente nublado | 16°C – 24°C
  2025-05-14: Chuva isolada        | 15°C – 21°C
───────────────────────────────────────────────────────
✅ JSON completo salvo em: resultado.json
```

### JSON gerado

```json
{
  "gerado_em": "2025-05-13 10:30:00",
  "noticias": {
    "agencia_brasil": [
      {
        "titulo": "Governo anuncia novo pacote de medidas econômicas",
        "resumo": "O ministério da fazenda divulgou nesta terça-feira...",
        "link": "https://agenciabrasil.ebc.com.br/..."
      }
    ]
  },
  "cotacoes": {
    "Dólar (USD)": {
      "compra": 5.12,
      "venda": 5.13,
      "variacao": "-0.3",
      "atualizacao": "2025-05-13 10:28:00"
    }
  },
  "clima": {
    "cidade": "São Paulo - SP",
    "previsao": [
      {
        "data": "2025-05-13",
        "tempo": "Parcialmente nublado",
        "min_°C": 16,
        "max_°C": 24,
        "chuva_%": 20
      }
    ]
  }
}
```

---

## ⚠️ Observações

- O scraping de portais como o G1 pode parar de funcionar caso o site **altere sua estrutura HTML**. Nesses casos, basta atualizar os seletores CSS no código.
- As APIs do CPTEC/INPE e AwesomeAPI são públicas e gratuitas, mas podem ter instabilidades ocasionais.
- Use com responsabilidade: evite requisições em excesso ao mesmo domínio.
