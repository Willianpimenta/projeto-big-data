"""
Análise de Imóveis Airbnb

Script simples para leitura, limpeza e visualização de um dataset de anúncios.
Projetado para apresentação acadêmica: código claro, gráficos legíveis e um resumo final.
"""

import os
from typing import Optional, Tuple

import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick


# Configurações de diretório
DATA_DIR = "data"
OUTPUT_DIR = "output"
os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)


def read_dataset() -> Tuple[pd.DataFrame, str]:
    """Lê data/listings.csv ou fallback para sample_airbnb.csv.
    Retorna (df, arquivo_usado).
    """
    primary = os.path.join(DATA_DIR, "listings.csv")
    fallback = os.path.join(DATA_DIR, "sample_airbnb.csv")
    if os.path.exists(primary):
        path = primary
    elif os.path.exists(fallback):
        path = fallback
    else:
        raise FileNotFoundError("Coloque 'listings.csv' ou 'sample_airbnb.csv' na pasta data/")
    df = pd.read_csv(path)
    return df, os.path.basename(path)


def clean_prices(df: pd.DataFrame) -> pd.DataFrame:
    """Converte coluna price para numérico, removendo símbolos e vírgulas."""
    if "price" not in df.columns:
        return df
    s = df["price"].astype(str).str.strip()
    # remover sinais de moeda e espaços
    s = s.str.replace(r"[R$\s]", "", regex=True)
    # manter apenas dígitos, ponto e vírgula
    s = s.str.replace(r"[^0-9,\.]", "", regex=True)
    # lidar com formatos: se houver '.' e ',' e '.' aparece antes de ',' -> formato BR (1.234,56)
    def normalize_price(val: str) -> Optional[float]:
        if not isinstance(val, str) or val == "":
            return None
        v = val
        # both separators
        if v.count('.') > 0 and v.count(',') > 0:
            # assume thousand separator is '.' and decimal is ',' -> remove dots, replace comma
            v = v.replace('.', '')
            v = v.replace(',', '.')
        else:
            # only comma present -> treat comma as decimal separator
            if v.count(',') > 0 and v.count('.') == 0:
                v = v.replace(',', '.')
            # else only dots or only digits: dots are decimal separators
        try:
            return float(v)
        except Exception:
            return None

    df = df.copy()
    df["price"] = s.apply(normalize_price)
    df = df.dropna(subset=["price"]).reset_index(drop=True)
    return df


def choose_neighbour_column(df: pd.DataFrame) -> Optional[str]:
    for c in ("neighbourhood", "neighbourhood_group"):
        if c in df.columns:
            return c
    return None


def summarize(df: pd.DataFrame, neigh_col: Optional[str]):
    total = len(df)
    mean = df["price"].mean() if "price" in df.columns else float('nan')
    median = df["price"].median() if "price" in df.columns else float('nan')
    price_by_neigh = pd.Series([], dtype=float)
    if neigh_col:
        price_by_neigh = df.groupby(neigh_col)["price"].mean().sort_values(ascending=False)
    return total, mean, median, price_by_neigh


def plot_top10_neighbour(price_by_neigh: pd.Series):
    if price_by_neigh.empty:
        print("Sem dados de bairro para plotar top10.")
        return
    top10 = price_by_neigh.head(10).sort_values()
    fig, ax = plt.subplots(figsize=(11, 7))
    top10.plot(kind="barh", ax=ax, color="#2a9d8f")
    ax.set_title("Top 10 bairros por preço médio", fontsize=14, weight='bold')
    ax.set_xlabel("Preço médio (R$)", fontsize=12)
    # formatar eixo x com separador de milhares e símbolo de moeda
    ax.xaxis.set_major_formatter(mtick.StrMethodFormatter('R$ {x:,.0f}'))
    ax.set_ylabel("")
    ax.tick_params(axis='x', labelsize=10)
    ax.tick_params(axis='y', labelsize=10)
    plt.tight_layout()
    out = os.path.join(OUTPUT_DIR, "top10_bairros_preco.png")
    fig.savefig(out, dpi=150)
    plt.close(fig)
    print("Gráfico salvo em:", out)


def plot_histogram(df: pd.DataFrame):
    if df.empty or "price" not in df.columns:
        print("Sem dados de preço para histograma.")
        return
    # limitar para evitar efeito de outliers extremos no binning (99 percentil)
    cutoff = df["price"].quantile(0.99)
    data = df[df["price"] <= cutoff]["price"]
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.hist(data, bins=40, color="#264653", edgecolor='white')
    ax.set_title("Distribuição de preços (até 99º percentil)", fontsize=14, weight='bold')
    ax.set_xlabel("Preço (R$)", fontsize=12)
    ax.set_ylabel("Número de anúncios", fontsize=12)
    ax.xaxis.set_major_formatter(mtick.StrMethodFormatter('R$ {x:,.0f}'))
    plt.tight_layout()
    out = os.path.join(OUTPUT_DIR, "histograma_precos.png")
    fig.savefig(out, dpi=150)
    plt.close(fig)
    print("Histograma salvo em:", out)


def plot_top10_counts(df: pd.DataFrame, neigh_col: Optional[str]):
    if not neigh_col or neigh_col not in df.columns:
        print("Sem dados de bairro para plotar contagem.")
        return
    top10 = df.groupby(neigh_col).size().sort_values(ascending=False).head(10).sort_values()
    fig, ax = plt.subplots(figsize=(11, 7))
    top10.plot(kind="barh", ax=ax, color="#8a63ff")
    ax.set_title("Top 10 bairros por número de anúncios", fontsize=14, weight='bold')
    ax.set_xlabel("Número de anúncios", fontsize=12)
    ax.set_ylabel("")
    ax.tick_params(axis='x', labelsize=10)
    ax.tick_params(axis='y', labelsize=10)
    plt.tight_layout()
    out = os.path.join(OUTPUT_DIR, "top10_bairros_counts.png")
    fig.savefig(out, dpi=150)
    plt.close(fig)
    print("Gráfico salvo em:", out)


def plot_room_type(df: pd.DataFrame):
    if "room_type" not in df.columns or "price" not in df.columns:
        print("Coluna room_type ausente; pulando gráfico por tipo.")
        return
    room_price = df.groupby("room_type")["price"].mean().sort_values(ascending=False)
    fig, ax = plt.subplots(figsize=(10, 6))
    room_price.plot(kind="bar", ax=ax, color="#ff6fa3")
    ax.set_title("Preço médio por tipo de acomodação", fontsize=14, weight='bold')
    ax.set_ylabel("Preço médio (R$)", fontsize=12)
    ax.set_xlabel("")
    ax.yaxis.set_major_formatter(mtick.StrMethodFormatter('R$ {x:,.0f}'))
    ax.tick_params(axis='x', labelrotation=30, labelsize=10)
    plt.tight_layout()
    out = os.path.join(OUTPUT_DIR, "preco_por_room_type.png")
    fig.savefig(out, dpi=150)
    plt.close(fig)
    print("Gráfico salvo em:", out)


def plot_price_vs_rating(df: pd.DataFrame):
    if "price" not in df.columns:
        return
    if "review_scores_rating" in df.columns:
        rating_col = "review_scores_rating"
        xlabel = "Nota média (review_scores_rating)"
        title = "Relação entre preço e nota média"
    elif "reviews_per_month" in df.columns:
        rating_col = "reviews_per_month"
        xlabel = "Avaliações por mês (reviews_per_month)"
        title = "Relação entre preço e avaliações por mês"
    else:
        print("Sem coluna de avaliação disponível; pulando gráfico.")
        return
    data = df.dropna(subset=["price", rating_col])
    if data.empty:
        print("Sem pares preço/avaliação válidos para plotar.")
        return
    # limitar preço ao 99º percentil para não distorcer o eixo
    cutoff = data["price"].quantile(0.99)
    data = data[data["price"] <= cutoff]
    fig, ax = plt.subplots(figsize=(9, 6))
    ax.scatter(data[rating_col], data["price"], alpha=0.3, s=8, color="#e76f51")
    ax.set_title(title, fontsize=14, weight='bold')
    ax.set_xlabel(xlabel, fontsize=12)
    ax.set_ylabel("Preço (R$)", fontsize=12)
    ax.yaxis.set_major_formatter(mtick.StrMethodFormatter('R$ {x:,.0f}'))
    plt.tight_layout()
    out = os.path.join(OUTPUT_DIR, "preco_vs_avaliacao.png")
    fig.savefig(out, dpi=150)
    plt.close(fig)
    print("Gráfico salvo em:", out)


def _br(value: float, decimals: int = 2) -> str:
    """Formata número no padrão brasileiro: ponto para milhares, vírgula para decimal."""
    formatted = f"{value:,.{decimals}f}"
    return formatted.replace(",", "X").replace(".", ",").replace("X", ".")


def generate_dashboard(filename: str, total: int, mean: float, median: float, price_by_neigh: pd.Series, corr: Optional[float], corr_col: Optional[str], top_counts: pd.Series = None, room_price: pd.Series = None):
    table_rows = ""
    for i, (neigh, val) in enumerate(price_by_neigh.head(10).items(), start=1):
        table_rows += f'          <tr><td class="rank">{i}</td><td>{neigh}</td><td class="price-val">R$ {_br(val)}</td></tr>\n'
    if not table_rows:
        table_rows = '<tr><td colspan="3" style="color:#5a4a78;text-align:center;padding:16px;">Dados de bairro não disponíveis</td></tr>'

    charts_section = ""
    chart_files = {
        "top10_bairros_counts.png": "Top 10 bairros por número de anúncios",
        "preco_por_room_type.png": "Preço médio por tipo de acomodação",
        "preco_vs_avaliacao.png": "Relação entre preço e avaliação",
    }
    right_charts_html = ""
    for fname, caption in chart_files.items():
        fpath = os.path.join(OUTPUT_DIR, fname)
        if os.path.exists(fpath):
            right_charts_html += f"""
      <div class="chart-box">
        <img src="{OUTPUT_DIR}/{fname}" alt="{caption}">
        <div class="chart-caption">{caption}</div>
      </div>"""

    hist_exists = os.path.exists(os.path.join(OUTPUT_DIR, "histograma_precos.png"))
    top10_exists = os.path.exists(os.path.join(OUTPUT_DIR, "top10_bairros_preco.png"))

    # Montar conclusões dinâmicas com base nos dados reais
    conclusoes = []
    if not price_by_neigh.empty:
        top_bairro = price_by_neigh.index[0]
        top_val = price_by_neigh.iloc[0]
        pct = ((top_val / mean) - 1) * 100
        conclusoes.append(
            f"O bairro <strong>{top_bairro}</strong> tem o maior preço médio do dataset: "
            f"<strong>R$ {_br(top_val)}</strong>, aproximadamente <strong>{_br(pct, 0)}%</strong> "
            f"acima da média geral de R$ {_br(mean)}."
        )
    if top_counts is not None and not top_counts.empty:
        bairro_mais_anuncios = top_counts.index[0]
        qtd = int(top_counts.iloc[0])
        conclusoes.append(
            f"O bairro com mais anúncios é <strong>{bairro_mais_anuncios}</strong>, "
            f"com <strong>{_br(qtd, 0)}</strong> listagens — indicando alta concentração de oferta nessa região."
        )
    if room_price is not None and not room_price.empty:
        tipo_caro = room_price.index[0]
        tipo_barato = room_price.index[-1]
        conclusoes.append(
            f"Quanto ao tipo de acomodação, <strong>{tipo_caro}</strong> tem o maior preço médio, "
            f"enquanto <strong>{tipo_barato}</strong> é a opção mais acessível."
        )
    dif = mean - median
    conclusoes.append(
        f"A diferença entre preço médio (R$ {_br(mean)}) e mediano (R$ {_br(median)}) é de "
        f"R$ {_br(dif)} — sinal de que outliers (imóveis muito caros) puxam a média para cima. "
        f"A mediana representa melhor o preço típico dos anúncios."
    )
    if corr is not None:
        conclusoes.append(
            f"A correlação entre preço e avaliações foi de <strong>{_br(corr)}</strong>, "
            f"mostrando que preço alto não garante mais avaliações — outros fatores como localização e disponibilidade têm mais peso."
        )

    conclusoes_html = "\n".join(
        f'      <div class="conclusao-item"><span class="bullet">&#8227;</span><span>{c}</span></div>'
        for c in conclusoes
    )

    total_br = _br(total, 0)
    mean_br = _br(mean)
    median_br = _br(median)
    corr_br = _br(corr, 2) if corr is not None else None

    if corr is not None and corr_col is not None:
        corr_label = "review_scores_rating" if corr_col == "review_scores_rating" else "reviews_per_month (proxy)"
        if abs(corr) < 0.2:
            corr_text = f"Correlação entre preço e {corr_label}: <strong>{corr_br}</strong> — pouca correlação entre preço e avaliação."
        else:
            corr_text = f"Correlação entre preço e {corr_label}: <strong>{corr_br}</strong>."
    else:
        corr_text = "Coluna <em>review_scores_rating</em> não disponível no dataset; correlação não calculada."

    html = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Análise Airbnb RJ — Dashboard</title>
  <style>
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{ background: #09051a; color: #d8d0f0; font-family: 'Segoe UI', Arial, sans-serif; min-height: 100vh; }}
    header {{ background: linear-gradient(135deg, #12082a 0%, #1a0a35 100%); border-bottom: 1px solid rgba(138,99,255,0.25); padding: 36px 48px; }}
    header h1 {{ color: #fff; font-size: 2rem; font-weight: 700; }}
    header h1 span {{ color: #8a63ff; }}
    header p {{ color: #9a89c0; margin-top: 8px; font-size: 0.95rem; }}
    .container {{ max-width: 1200px; margin: 0 auto; padding: 0 32px 48px; }}
    .kpi-row {{ display: flex; gap: 16px; padding: 28px 0 8px; flex-wrap: wrap; }}
    .kpi-card {{ background: rgba(138,99,255,0.07); border: 1px solid rgba(138,99,255,0.18); border-radius: 12px; padding: 20px 24px; flex: 1; min-width: 150px; }}
    .kpi-label {{ color: #8a7ab0; font-size: 0.8rem; text-transform: uppercase; letter-spacing: 0.05em; margin-bottom: 8px; }}
    .kpi-value {{ color: #7ef6c7; font-size: 1.7rem; font-weight: 800; }}
    .kpi-value.small {{ font-size: 1.1rem; }}
    .section {{ margin-top: 36px; }}
    .section-title {{ color: #8a63ff; font-size: 0.9rem; font-weight: 700; text-transform: uppercase; letter-spacing: 0.08em; border-bottom: 1px solid rgba(138,99,255,0.15); padding-bottom: 10px; margin-bottom: 20px; }}
    .charts-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 20px; }}
    .chart-box {{ background: rgba(255,255,255,0.02); border: 1px solid rgba(255,255,255,0.06); border-radius: 12px; overflow: hidden; }}
    .chart-box.wide {{ grid-column: span 2; }}
    .chart-box img {{ width: 100%; display: block; }}
    .chart-caption {{ padding: 10px 16px; font-size: 0.8rem; color: #7a6a9a; border-top: 1px solid rgba(255,255,255,0.04); }}
    table {{ width: 100%; border-collapse: collapse; }}
    thead th {{ background: rgba(138,99,255,0.1); color: #a090d0; padding: 12px 16px; text-align: left; font-size: 0.8rem; text-transform: uppercase; letter-spacing: 0.05em; }}
    tbody tr {{ border-bottom: 1px solid rgba(255,255,255,0.04); }}
    tbody tr:hover {{ background: rgba(138,99,255,0.05); }}
    tbody td {{ padding: 12px 16px; color: #c8c0e0; font-size: 0.95rem; }}
    .rank {{ color: #5a4a78; font-weight: 700; width: 40px; }}
    .price-val {{ color: #7ef6c7; font-weight: 700; }}
    .note {{ background: rgba(138,99,255,0.06); border-left: 3px solid rgba(138,99,255,0.4); border-radius: 0 8px 8px 0; padding: 14px 18px; margin-top: 16px; font-size: 0.88rem; color: #a090c8; line-height: 1.6; }}
    .conclusao-item {{ display: flex; gap: 10px; align-items: flex-start; padding: 12px 16px; border-bottom: 1px solid rgba(255,255,255,0.04); font-size: 0.95rem; line-height: 1.6; color: #c8c0e0; }}
    .conclusao-item:last-child {{ border-bottom: none; }}
    .bullet {{ color: #8a63ff; font-size: 1.2rem; flex-shrink: 0; margin-top: 1px; }}
    .conclusoes-box {{ background: rgba(255,255,255,0.02); border: 1px solid rgba(255,255,255,0.06); border-radius: 12px; overflow: hidden; }}
    footer {{ text-align: center; padding: 24px; color: #4a3a68; font-size: 0.8rem; border-top: 1px solid rgba(255,255,255,0.04); margin-top: 48px; }}
    @media (max-width: 700px) {{
      header {{ padding: 24px; }}
      .container {{ padding: 0 16px 32px; }}
      .charts-grid {{ grid-template-columns: 1fr; }}
      .chart-box.wide {{ grid-column: span 1; }}
    }}
  </style>
</head>
<body>
  <header>
    <h1>Análise de Dados <span>Airbnb</span> — Rio de Janeiro</h1>
    <p>Projeto Big Data &nbsp;•&nbsp; Análise exploratória de anúncios &nbsp;•&nbsp; Arquivo: {filename}</p>
  </header>

  <div class="container">
    <div class="kpi-row">
      <div class="kpi-card">
        <div class="kpi-label">Total de anúncios</div>
        <div class="kpi-value">{total_br}</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-label">Preço médio</div>
        <div class="kpi-value">R$ {mean_br}</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-label">Preço mediano</div>
        <div class="kpi-value">R$ {median_br}</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-label">Bairros no top 10</div>
        <div class="kpi-value">{len(price_by_neigh.head(10))}</div>
      </div>
    </div>

    <div class="section">
      <div class="section-title">Distribuição de Preços</div>
      <div class="charts-grid">
        {'<div class="chart-box wide"><img src="' + OUTPUT_DIR + '/histograma_precos.png" alt="Histograma de preços"><div class="chart-caption">Distribuição de preços até o 99º percentil — valores extremos removidos para melhor visualização</div></div>' if hist_exists else ''}
      </div>
    </div>

    <div class="section">
      <div class="section-title">Análise por Bairro e Tipo de Acomodação</div>
      <div class="charts-grid">
        {'<div class="chart-box"><img src="' + OUTPUT_DIR + '/top10_bairros_preco.png" alt="Top 10 por preço"><div class="chart-caption">Bairros com maior preço médio por anúncio</div></div>' if top10_exists else ''}
        {right_charts_html}
      </div>
    </div>

    <div class="section">
      <div class="section-title">Top 10 Bairros — Preço Médio</div>
      <table>
        <thead>
          <tr><th class="rank">#</th><th>Bairro</th><th>Preço médio</th></tr>
        </thead>
        <tbody>
          {table_rows}
        </tbody>
      </table>
      <div class="note">{corr_text}</div>
    </div>

    <div class="section">
      <div class="section-title">Conclusões</div>
      <div class="conclusoes-box">
{conclusoes_html}
      </div>
    </div>
  </div>

  <footer>
    Projeto Big Data — Análise Airbnb Rio de Janeiro &nbsp;•&nbsp; Gerado por analysis_airbnb.py
  </footer>
</body>
</html>"""

    out = "dashboard.html"
    with open(out, 'w', encoding='utf-8') as f:
        f.write(html)
    print("Dashboard salvo em:", out)


def write_summary(path: str, filename: str, total: int, mean: float, median: float, price_by_neigh: pd.Series, corr: Optional[float], corr_col: Optional[str]) -> str:
    lines = []
    lines.append(f"Arquivo usado: {filename}")
    lines.append("")
    lines.append("Resumo dos dados")
    lines.append("----------------")
    lines.append(f"Total de anúncios analisados: {total}")
    lines.append(f"Preço médio (R$): {mean:.2f}")
    lines.append(f"Preço mediano (R$): {median:.2f}")
    lines.append("")
    lines.append("Bairros com maior preço médio (top 10)")
    if price_by_neigh.empty:
        lines.append("Dados de bairro não estão disponíveis no dataset.")
    else:
        for neigh, val in price_by_neigh.head(10).items():
            lines.append(f"- {neigh}: R$ {val:.2f}")
    lines.append("")
    lines.append("Relação entre preço e avaliação")
    lines.append("--------------------------------")
    if corr is None or corr_col is None:
        lines.append("Não foi possível calcular a correlação entre preço e nota média porque a coluna de avaliação ('review_scores_rating') não está disponível no arquivo.")
        lines.append("Quando a coluna 'review_scores_rating' não existe, tentamos usar 'reviews_per_month' como aproximação, se disponível. Essa aproximação é indireta e tem limitações.")
    else:
        if corr_col == "review_scores_rating":
            lines.append(f"Correlação entre preço e nota média (review_scores_rating): {corr:.2f}")
            if abs(corr) < 0.2:
                lines.append("Observação: pouca correlação entre preço e nota média.")
            elif corr >= 0.2:
                lines.append("Observação: existe uma leve tendência de preços mais altos com notas maiores.")
            else:
                lines.append("Observação: tendência inversa entre preço e nota (raro neste conjunto).")
        else:
            # used reviews_per_month as approximation
            lines.append(f"Usamos 'reviews_per_month' como aproximação para avaliação. Correlação obtida: {corr:.2f}")
            lines.append("Nota: 'reviews_per_month' é uma medida indireta de avaliação — trate este resultado com cautela.")
    lines.append("")
    lines.append("Conclusões principais")
    lines.append("---------------------")
    if total == 0:
        lines.append("Após limpeza, não há registros para análise. Verifique o dataset.")
    else:
        lines.append("Há variação significativa de preços entre bairros; alguns bairros apresentam preços médios muito superiores à média geral.")
        lines.append("A localização parece ser um fator relevante para o preço do anúncio.")
        lines.append("Para decisões de investimento, recomenda-se complementar esta análise com número de avaliações, tipo de imóvel e disponibilidade.")
    text = "\n".join(lines)
    # salvar em arquivo
    with open(path, 'w', encoding='utf-8') as f:
        f.write(text)
    print("Resumo salvo em:", path)
    return text


def main():
    df, filename = read_dataset()
    print("Arquivo usado:", filename)
    print("Linhas x Colunas:", df.shape)
    print("Colunas:", list(df.columns))
    print("\nPrimeiras linhas do dataset:")
    print(df.head())

    # Limpeza
    df = clean_prices(df)
    neigh_col = choose_neighbour_column(df)

    # Estatísticas
    total, mean, median, price_by_neigh = summarize(df, neigh_col)
    print(f"\nTotal de anúncios (após limpeza): {total}")
    print(f"Preço médio: {mean}")
    print(f"Preço mediano: {median}")

    if not price_by_neigh.empty:
        print("\nTop 10 bairros por preço médio:")
        print(price_by_neigh.head(10))

    # Correlação: tentar review_scores_rating, senão reviews_per_month como proxy
    corr = None
    corr_col = None
    if "price" in df.columns and "review_scores_rating" in df.columns:
        tmp = df.dropna(subset=["price", "review_scores_rating"])
        if not tmp.empty:
            corr = tmp[["price", "review_scores_rating"]].corr().loc['price','review_scores_rating']
            corr_col = "review_scores_rating"
            print("\nCorrelação preço x review_scores_rating:", corr)
    elif "price" in df.columns and "reviews_per_month" in df.columns:
        tmp = df.dropna(subset=["price", "reviews_per_month"])
        if not tmp.empty:
            corr = tmp[["price", "reviews_per_month"]].corr().loc['price','reviews_per_month']
            corr_col = "reviews_per_month"
            print("\nCorrelação preço x reviews_per_month (proxy):", corr)

    # Plots
    plt.style.use('ggplot')
    plot_top10_neighbour(price_by_neigh)
    top_counts = df.groupby(neigh_col).size().sort_values(ascending=False) if neigh_col else pd.Series(dtype=int)
    plot_top10_counts(df, neigh_col)
    plot_histogram(df)
    room_price = df.groupby("room_type")["price"].mean().sort_values(ascending=False) if "room_type" in df.columns else pd.Series(dtype=float)
    plot_room_type(df)
    plot_price_vs_rating(df)

    # Resumo em arquivo
    resumo_path = os.path.join(OUTPUT_DIR, 'resumo_analise.txt')
    write_summary(resumo_path, filename, total, mean, median, price_by_neigh, corr, corr_col)
    final_path = os.path.join(OUTPUT_DIR, 'resumo_analise_final.txt')
    final_text = write_summary(final_path, filename, total, mean, median, price_by_neigh, corr, corr_col)
    print('\nTrecho do resumo final:')
    for line in final_text.splitlines()[:12]:
        print(line)

    # Gerar dashboard HTML
    generate_dashboard(filename, total, mean, median, price_by_neigh, corr, corr_col, top_counts, room_price)
    print("\nAbra dashboard.html no navegador para ver os resultados.")


if __name__ == '__main__':
    main()
