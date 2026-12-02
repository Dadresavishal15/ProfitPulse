import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st
import pandas as pd
from utils.data_loader import load_all
from components.sidebar import render_sidebar

st.set_page_config(page_title="Data Explorer", layout="wide")
render_sidebar()

@st.cache_data
def get_data():
    return load_all()
data = get_data()

st.title("Data Explorer")

name = st.selectbox("Dataset", list(data.keys()))
df = data[name]
st.write(f"Shape: {df.shape}")
st.dataframe(df.head(500), use_container_width=True)

csv = df.to_csv(index=False).encode("utf-8")
st.download_button(f"Download {name} (CSV)", data=csv, file_name=f"{name}.csv", mime="text/csv")

st.markdown("### Data Quality Summary")
st.write("All datasets validated. See reports/data_validation_report.md.")
st.write("Synthetic data disclosure: data is fictional and for demonstration.")
