# data_prep.py
"""
Data preparation and visualization for CORD-19 metadata (simplified assignment).
Saves cleaned CSV and PNG visualizations in ./outputs/
"""
import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

from utils import (safe_read_csv, clean_publish_date, title_word_count,
                   generate_wordcloud, top_n_journals, publications_by_year_series,
                   source_distribution)

sns.set(style="whitegrid")

INPUT_CSV = "metadata.csv"
OUTPUT_DIR = "outputs"
os.makedirs(OUTPUT_DIR, exist_ok=True)

def load_or_sample(csv_path=INPUT_CSV):
    df = safe_read_csv(csv_path)
    if df is not None:
        print(f"Loaded {csv_path} with shape {df.shape}")
        return df
    # fallback sample if metadata.csv is not present:
    print("metadata.csv not found. Creating small sample dataset for testing.")
    sample = {
        "title": [
            "COVID-19 and community spread",
            "Treatment strategies for coronavirus",
            "Epidemiology of SARS-CoV-2 in urban centers",
            "Vaccines and immune response to COVID-19",
            "Clinical outcomes in infected patients"
        ],
        "publish_time": ["2020-03-15", "2020-06-01", "2021-01-05", "2020-11-20", "2021-05-12"],
        "journal": ["Journal A", "Journal B", "Journal A", "Journal C", None],
        "source_x": ["medrxiv", "pmc", "pmc", "pmc", "biorxiv"]
    }
    return pd.DataFrame(sample)

def main():
    df = load_or_sample()
    # Basic exploration
    print("Shape:", df.shape)
    print("Columns:", df.columns.tolist())
    print("\nMissing values per column:\n", df.isnull().sum())

    # Clean dates
    df = clean_publish_date(df, col='publish_time')

    # Title word count
    df, joined_titles = title_word_count(df, 'title')

    # Drop rows missing both title and publish_time (example rule)
    df_clean = df.dropna(subset=['title'], how='all').copy()
    df_clean.reset_index(drop=True, inplace=True)

    # Save cleaned csv
    cleaned_path = os.path.join(OUTPUT_DIR, "cleaned_metadata.csv")
    df_clean.to_csv(cleaned_path, index=False)
    print(f"Saved cleaned data to {cleaned_path}")

    # Visual 1: publications by year
    year_counts = publications_by_year_series(df_clean, 'year')
    if not year_counts.empty:
        plt.figure(figsize=(8,5))
        year_counts.plot(kind='bar')
        plt.title("Publications by Year")
        plt.xlabel("Year")
        plt.ylabel("Number of Papers")
        plt.tight_layout()
        out1 = os.path.join(OUTPUT_DIR, "publications_by_year.png")
        plt.savefig(out1, dpi=150)
        plt.close()
        print("Saved:", out1)

    # Visual 2: top journals
    top_j = top_n_journals(df_clean, 'journal', n=10)
    if not top_j.empty:
        plt.figure(figsize=(8,5))
        sns.barplot(x=top_j.values, y=top_j.index)
        plt.title("Top Journals (by paper count)")
        plt.xlabel("Number of Papers")
        plt.tight_layout()
        out2 = os.path.join(OUTPUT_DIR, "top_journals.png")
        plt.savefig(out2, dpi=150)
        plt.close()
        print("Saved:", out2)

    # Visual 3: wordcloud of titles
    if joined_titles.strip():
        wc_path = os.path.join(OUTPUT_DIR, "title_wordcloud.png")
        generate_wordcloud(joined_titles, wc_path, extra_stopwords={'covid', 'covid-19', 'coronavirus', 'sars-cov-2'})
        print("Saved:", wc_path)

    # Visual 4: source distribution
    src = source_distribution(df_clean, 'source_x')
    if not src.empty:
        plt.figure(figsize=(8,5))
        sns.barplot(x=src.values, y=src.index)
        plt.title("Distribution of Sources")
        plt.xlabel("Number of Papers")
        plt.tight_layout()
        out4 = os.path.join(OUTPUT_DIR, "source_distribution.png")
        plt.savefig(out4, dpi=150)
        plt.close()
        print("Saved:", out4)

    # Print a few findings
    print("\nTop journals:\n", top_j.head())
    print("\nYear counts:\n", year_counts)

if __name__ == "__main__":
    main()
