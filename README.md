Projeto: Análise de Dados de Imóveis Airbnb

# Projeto: Análise de Dados — Airbnb Rio de Janeiro

## Descrição

Análise exploratória de anúncios do Airbnb no Rio de Janeiro. O projeto identifica padrões de preço por bairro, distribui os preços e investiga a relação entre preço e avaliação quando disponível.

## Conteúdo do repositório

- `analysis_airbnb.py` — script principal: leitura, limpeza, análise, geração de gráficos e dashboard
- `apresentacao_airbnb.ipynb` — notebook interativo para apresentação
- `dashboard.html` — página HTML com os resultados (abrir no navegador)
- `data/listings.csv` — arquivo de dados (colocar aqui antes de rodar)
- `output/` — gráficos e resumos gerados pelo script
- `requirements.txt` — dependências do projeto

## Fonte dos dados

O dataset utilizado é o **Inside Airbnb** (Rio de Janeiro), disponível gratuitamente em:
[http://insideairbnb.com/get-the-data/](http://insideairbnb.com/get-the-data/)

Baixe o arquivo `listings.csv` referente ao Rio de Janeiro e coloque-o na pasta `data/`.

## Como executar

**1. Criar e ativar o ambiente virtual:**

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

**2. Colocar o arquivo de dados:**

Coloque o arquivo `listings.csv` dentro da pasta `data/`.

**3. Rodar o script:**

```bash
python3 analysis_airbnb.py
```

**4. Ver o dashboard:**

Abra o arquivo `dashboard.html` no navegador — ele será atualizado automaticamente toda vez que o script rodar.

## O que é gerado

Na pasta `output/`:

| Arquivo | Descrição |
|---|---|
| `histograma_precos.png` | Distribuição de preços (até 99º percentil) |
| `top10_bairros_preco.png` | Top 10 bairros por preço médio |
| `top10_bairros_counts.png` | Top 10 bairros por número de anúncios |
| `preco_por_room_type.png` | Preço médio por tipo de acomodação |
| `preco_vs_avaliacao.png` | Relação entre preço e avaliação |
| `resumo_analise.txt` | Resumo com principais métricas |
| `resumo_analise_final.txt` | Resumo detalhado para apresentação |

## Resultados (última execução)

- Total de anúncios analisados: **38.670**
- Preço médio: **R$ 717,54**
- Preço mediano: **R$ 317,00**
- Bairros mais caros: Estácio, Joá, São Conrado, Anchieta, Itanhangá

## Notebook

Para abrir no VS Code: clique em `apresentacao_airbnb.ipynb`.
Para abrir no Jupyter: ative o venv e rode `jupyter notebook`.
