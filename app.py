# app.py
import streamlit as st
import pandas as pd
import os
from utils import safe_read_csv, clean_publish_date
from data_prep import OUTPUT_DIR  # we used OUTPUT_DIR there

st.set_page_config(page_title="CORD-19 Data Explorer", layout="wide")

st.title("CORD-19 Data Explorer (Simplified)")
st.write("A simple Streamlit app for exploring CORD-19 metadata (assignment).")

# Load cleaned data if exists, otherwise attempt raw metadata.csv
cleaned_path = os.path.join("outputs", "cleaned_metadata.csv")
if os.path.exists(cleaned_path):
    df = pd.read_csv(cleaned_path, low_memory=False)
    st.success("Loaded cleaned dataset from outputs/cleaned_metadata.csv")
else:
    df = safe_read_csv("metadata.csv")
    if df is None:
        st.warning("metadata.csv not found and no cleaned file available. The app will use a small sample.")
        # create a small sample inline (same as data_prep fallback)
        df = pd.DataFrame({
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
        })
    else:
        st.info("Loaded metadata.csv (raw). Consider running data_prep.py to preprocess and create outputs/.")

# Ensure year column available
df = clean_publish_date(df, col='publish_time')

# Sidebar controls
st.sidebar.header("Filters")
min_year = int(df['year'].dropna().min()) if df['year'].notna().any() else 2019
max_year = int(df['year'].dropna().max()) if df['year'].notna().any() else 2022
year_range = st.sidebar.slider("Select year range", min_year, max_year, (min_year, max_year))

top_n = st.sidebar.slider("Top N journals to show", 3, 20, 10)

# Filter by year
mask = df['year'].between(year_range[0], year_range[1])
df_filtered = df[mask | df['year'].isna()]

st.header(f"Publications from {year_range[0]} to {year_range[1]}")
st.write(f"Total papers in selection: **{len(df_filtered)}**")

# Show sample table
st.subheader("Sample of dataset")
st.dataframe(df_filtered.head(20))

# Show visuals from outputs if present; otherwise show simple inline charts
col1, col2 = st.columns(2)
with col1:
    pub_path = os.path.join("outputs", "publications_by_year.png")
    if os.path.exists(pub_path):
        st.image(pub_path, caption="Publications by Year", use_column_width=True)
    else:
        st.subheader("Publications by year (inline)")
        year_counts = df_filtered['year'].value_counts().sort_index()
        st.bar_chart(year_counts)

with col2:
    top_j_path = os.path.join("outputs", "top_journals.png")
    if os.path.exists(top_j_path):
        st.image(top_j_path, caption="Top Journals", use_column_width=True)
    else:
        st.subheader("Top journals (inline)")
        top_j = df_filtered['journal'].fillna("Unknown").value_counts().head(top_n)
        st.bar_chart(top_j)

st.subheader("Title Word Cloud")
wc_path = os.path.join("outputs", "title_wordcloud.png")
if os.path.exists(wc_path):
    st.image(wc_path, use_column_width=True)
else:
    st.write("Wordcloud not generated yet. Run `python data_prep.py` to create the outputs.")

st.subheader("Source distribution")
src_path = os.path.join("outputs", "source_distribution.png")
if os.path.exists(src_path):
    st.image(src_path, use_column_width=True)
else:
    st.write("Source distribution plot not generated yet. Run `python data_prep.py` to create the outputs.")

st.markdown("---")
st.write("**Notes:** Run `python data_prep.py` first to create cleaned data and PNG visualizations in the `outputs/` folder. Then run this app with `streamlit run app.py`.")
