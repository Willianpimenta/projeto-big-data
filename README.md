Projeto: Análise de Dados de Imóveis Airbnb

# Projeto: Análise de Dados de Imóveis (Airbnb)

Descrição
--------
Este projeto faz uma análise exploratória de um conjunto de anúncios do Airbnb. O objetivo é identificar padrões de preço por bairro, entender a distribuição de preços e investigar a relação entre preço e avaliação quando disponível.

Objetivo
--------
Preparar um conjunto de resultados e gráficos claros para apresentação acadêmica, com código simples e reproduzível.

Conteúdo do repositório
-----------------------
- `analysis_airbnb.py` — script principal que realiza leitura, limpeza, análise e geração de gráficos.
- `data/listings.csv` — arquivo de dados (use este como principal). Se não existir, o script usa `data/sample_airbnb.csv`.
- `output/` — pasta onde os gráficos e o resumo são salvos.
- `requirements.txt` — dependências (pandas, matplotlib).
 - `apresentacao_airbnb.ipynb` — notebook pronto para apresentação com gráficos e análises.

Como executar
--------------
1. Criar e ativar um ambiente virtual (recomendado):

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

2. Coloque o arquivo de dados em `data/listings.csv`.

3. Execute o script:

```bash
python3 analysis_airbnb.py
```

4. Os resultados aparecerão na pasta `output/`:
   - `top10_bairros_preco.png` — barra com os 10 bairros mais caros por preço médio.
   - `histograma_precos.png` — histograma da distribuição de preços (limitado ao 99º percentil para legibilidade).
   - `preco_vs_avaliacao.png` — relação preço x avaliação (se a coluna de avaliação existir).
   - `resumo_analise.txt` — arquivo com principais métricas e conclusões.
      - `resumo_analise_final.txt` — resumo final em linguagem pronta para apresentação.

   Notebook
   --------
   Um notebook interativo foi adicionado: `apresentacao_airbnb.ipynb`.

   Como abrir o notebook:
   - No VS Code: abra a pasta do projeto e clique no arquivo `apresentacao_airbnb.ipynb` para abrir no editor de notebooks.
   - No Jupyter: ative o venv e rode `jupyter notebook` ou `jupyter lab`, depois abra `apresentacao_airbnb.ipynb`.

   Como executar o notebook:
   1. Ative o ambiente virtual como mostrado acima.
   2. No VS Code, execute as células sequencialmente (Run Cell). No Jupyter, abra o notebook e clique em "Run" nas células.
   3. Todos os gráficos serão exibidos inline e também salvos em `output/`.

O que foi analisado
-------------------
- Leitura e limpeza da coluna `price` (remoção de símbolos e conversão numérica).
- Cálculo de estatísticas básicas: total de anúncios, preço médio e mediano.
- Agrupamento por bairro (quando disponível) e listagem dos 10 bairros mais caros.
- Distribuição de preços com remoção de outliers extremos para melhor visualização.
- Correlação entre preço e `review_scores_rating` quando esta coluna está presente.

Exemplo de resultados
---------------------
- Total de anúncios analisados: 38670
- Preço médio (R$): 717.54
- Preço mediano (R$): 317.00
- Top bairros (exemplo): Estácio, Joá, São Conrado, Anchieta, Itanhangá

Notas finais
-----------
- O script foi escrito com foco em clareza e em resultados fáceis de explicar em uma apresentação.
- Para melhorar a análise, considere filtrar por `room_type` ou remover outliers antes de calcular médias.
- Se quiser, eu posso gerar um notebook Jupyter com as mesmas etapas para uso em slides.
