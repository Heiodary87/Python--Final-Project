# utils.py
import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from wordcloud import WordCloud, STOPWORDS
import re
import nltk

# Ensure NLTK resources (download once)
try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt', quiet=True)
try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords', quiet=True)

from nltk.corpus import stopwords

def safe_read_csv(path, nrows=None):
    """
    Safely read CSV; if file not found, returns None.
    """
    if not os.path.exists(path):
        return None
    try:
        return pd.read_csv(path, nrows=nrows, low_memory=False)
    except Exception as e:
        print(f"[safe_read_csv] Error reading {path}: {e}")
        return None

def clean_publish_date(df, col='publish_time'):
    """
    Convert publish_time (or provided column) to datetime, extract year.
    """
    if col not in df.columns:
        df['year'] = pd.NA
        return df
    df[col] = pd.to_datetime(df[col], errors='coerce')
    df['year'] = df[col].dt.year
    return df

def title_word_count(df, title_col='title'):
    """
    Create a column with word count for title and return joined text for wordcloud.
    """
    if title_col not in df.columns:
        df['title_wordcount'] = 0
        return df, ""
    df['title_clean'] = df[title_col].fillna("").astype(str)
    df['title_wordcount'] = df['title_clean'].apply(lambda s: len(s.split()))
    joined = " ".join(df['title_clean'].tolist())
    return df, joined

def generate_wordcloud(text, out_path, extra_stopwords=None, max_words=200):
    stop = set(STOPWORDS)
    if extra_stopwords:
        stop.update(extra_stopwords)
    wc = WordCloud(width=800, height=400, background_color='white',
                   stopwords=stop, max_words=max_words)
    wc.generate(text)
    plt.figure(figsize=(10, 5))
    plt.imshow(wc, interpolation='bilinear')
    plt.axis('off')
    plt.tight_layout()
    os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
    plt.savefig(out_path, dpi=150)
    plt.close()

def top_n_journals(df, journal_col='journal', n=10):
    if journal_col not in df.columns:
        return pd.Series(dtype=int)
    top = df[journal_col].fillna("Unknown").value_counts().head(n)
    return top

def publications_by_year_series(df, year_col='year'):
    if year_col not in df.columns:
        return pd.Series(dtype=int)
    counts = df[year_col].value_counts().sort_index()
    return counts

def source_distribution(df, source_col='source_x'):
    if source_col not in df.columns:
        return pd.Series(dtype=int)
    return df[source_col].fillna("Unknown").value_counts()
