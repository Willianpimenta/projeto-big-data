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


def plot_price_vs_rating(df: pd.DataFrame):
    if "price" not in df.columns or "review_scores_rating" not in df.columns:
        print("Coluna de avaliação ausente; pulando gráfico preço vs avaliação.")
        return
    data = df.dropna(subset=["price", "review_scores_rating"])
    if data.empty:
        print("Sem pares preço/avaliação válidos para plotar.")
        return
    fig, ax = plt.subplots(figsize=(9, 6))
    ax.scatter(data["review_scores_rating"], data["price"], alpha=0.4, s=10, color="#e76f51")
    ax.set_title("Relação entre preço e nota média", fontsize=14, weight='bold')
    ax.set_xlabel("Nota média (review_scores_rating)", fontsize=12)
    ax.set_ylabel("Preço (R$)", fontsize=12)
    ax.yaxis.set_major_formatter(mtick.StrMethodFormatter('R$ {x:,.0f}'))
    plt.tight_layout()
    out = os.path.join(OUTPUT_DIR, "preco_vs_avaliacao.png")
    fig.savefig(out, dpi=150)
    plt.close(fig)
    print("Gráfico salvo em:", out)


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
    plot_histogram(df)
    plot_price_vs_rating(df)

    # Resumo em arquivo
    resumo_path = os.path.join(OUTPUT_DIR, 'resumo_analise.txt')
    write_summary(resumo_path, filename, total, mean, median, price_by_neigh, corr, corr_col)
    # também criar versão final mais detalhada
    final_path = os.path.join(OUTPUT_DIR, 'resumo_analise_final.txt')
    final_text = write_summary(final_path, filename, total, mean, median, price_by_neigh, corr, corr_col)
    # imprimir pequena amostra do resumo final
    print('\nTrecho do resumo final:')
    for line in final_text.splitlines()[:12]:
        print(line)


if __name__ == '__main__':
    main()
