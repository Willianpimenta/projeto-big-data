# Airbnb Rio de Janeiro — Exploratory Data Analysis

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=flat&logo=python&logoColor=white)
![pandas](https://img.shields.io/badge/pandas-2.x-150458?style=flat&logo=pandas&logoColor=white)
![matplotlib](https://img.shields.io/badge/matplotlib-3.x-11557C?style=flat)
![Status](https://img.shields.io/badge/status-complete-34d399?style=flat)

> Exploratory analysis of **38,670 Airbnb listings** in Rio de Janeiro — uncovering pricing patterns, neighborhood dynamics, and accommodation trends from real open-source data.

---

## Overview

This project explores the [Inside Airbnb](http://insideairbnb.com/get-the-data/) dataset for Rio de Janeiro. The pipeline covers data cleaning, statistical analysis, and visual storytelling, delivered through a set of charts and an interactive HTML dashboard.

**Key questions answered:**
- Which neighborhoods command the highest average prices?
- How are prices distributed across the city?
- Does a higher price correlate with more reviews?
- What accommodation types drive the market?

---

## Key Findings

| Metric | Value |
|---|---|
| Total listings analyzed | **38,670** |
| Average price | **R$ 717.54** |
| Median price | **R$ 317.00** |
| Price–review correlation | **−0.05** (near zero) |
| Most expensive neighborhood | **Estácio** — R$ 7,003.15 avg |
| Most listed neighborhood | **Copacabana** — 12,073 listings |

> The gap between mean and median (R$ 400) signals a right-skewed distribution driven by luxury outliers. Median is a more reliable indicator of typical market price.

---

## Tech Stack

- **Python** — data processing pipeline
- **pandas** — data wrangling and aggregation
- **matplotlib / seaborn** — static visualizations
- **HTML / CSS** — custom dashboard for result delivery

---

## Project Structure

```
airbnb-rio-eda/
├── analysis_airbnb.py        # Main pipeline: load → clean → analyze → export
├── dashboard.html            # Visual dashboard (open in browser)
├── data/
│   └── listings.csv          # Source dataset (see Data section)
├── output/
│   ├── histograma_precos.png
│   ├── top10_bairros_preco.png
│   ├── top10_bairros_counts.png
│   ├── preco_por_room_type.png
│   ├── preco_vs_avaliacao.png
│   ├── resumo_analise.txt
│   └── resumo_analise_final.txt
└── requirements.txt
```

---

## Getting Started

**1. Clone and set up the environment**

```bash
git clone https://github.com/your-username/airbnb-rio-eda.git
cd airbnb-rio-eda

python3 -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

**2. Add the dataset**

Download `listings.csv` for Rio de Janeiro from [Inside Airbnb](http://insideairbnb.com/get-the-data/) and place it in the `data/` folder.

**3. Run the analysis**

```bash
python3 analysis_airbnb.py
```

**4. Open the dashboard**

Open `dashboard.html` in your browser. It reflects the latest run automatically.

---

## Generated Outputs

| File | Description |
|---|---|
| `histograma_precos.png` | Price distribution up to the 99th percentile |
| `top10_bairros_preco.png` | Top 10 neighborhoods by average price |
| `top10_bairros_counts.png` | Top 10 neighborhoods by listing count |
| `preco_por_room_type.png` | Average price by accommodation type |
| `preco_vs_avaliacao.png` | Price vs. review frequency scatter |
| `resumo_analise.txt` | Key metrics summary |
| `resumo_analise_final.txt` | Extended analysis report |

---

## Data Source

**Inside Airbnb** — open data initiative that publishes Airbnb listing data for cities worldwide.

- Source: [http://insideairbnb.com/get-the-data/](http://insideairbnb.com/get-the-data/)
- City: Rio de Janeiro, Brazil
- File: `listings.csv`

---

## Author

**Willian Rodrigues Pimenta**  
[GitHub](https://github.com/your-username) · [LinkedIn](https://linkedin.com/in/your-profile)
