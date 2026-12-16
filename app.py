import os
import re
import math

import pandas as pd
import streamlit as st
from dotenv import load_dotenv
from groq import Groq

# PAGE CONFIGURATION
st.set_page_config(page_title="Crop Yield Advisory", layout="wide")

load_dotenv()

def get_groq_api_key():
    """
    Read the Groq key from Streamlit Community Cloud Secrets first,
    then fall back to the local .env / environment variable.
    """
    secret_key = ""

    try:
        secret_key = st.secrets.get("GROQ_API_KEY", "")
    except Exception:
        # Streamlit secrets may not be configured in a local environment.
        secret_key = ""

    # Also accept lowercase spelling in case it was used in Secrets.
    if not secret_key:
        try:
            secret_key = st.secrets.get("groq_api_key", "")
        except Exception:
            secret_key = ""

    return str(secret_key or os.getenv("GROQ_API_KEY", "")).strip()


groq_api_key = get_groq_api_key()

try:
    client = Groq(api_key=groq_api_key) if groq_api_key else None
except Exception:
    client = None

st.title("🌱 Crop Yield Advisory Assistant")
st.write("Agriculture Data Analysis Dashboard")

# LOAD AND VALIDATE DATASET
required_columns = [
    "farm_id", "district", "crop", "season",
    "rainfall_mm", "fertilizer_kg", "yield_qtl"
]

SUPPORTED_FORMATS = [
    "csv", "xlsx", "xls", "json", "jsonl", "ndjson",
    "tsv", "txt", "parquet", "ods"
]

def read_dataset(uploaded_file):
    """
    Read a supported dataset format.
    Supported: CSV, Excel, JSON, JSON Lines, TSV, TXT, Parquet and ODS.
    """
    extension = uploaded_file.name.rsplit(".", 1)[-1].lower()

    if extension not in SUPPORTED_FORMATS:
        raise ValueError(
            "Unsupported file format. Please upload CSV, XLSX, XLS, "
            "JSON, JSONL, NDJSON, TSV, TXT, Parquet or ODS."
        )

    # Move to the beginning in case the uploaded file was read earlier.
    uploaded_file.seek(0)

    if extension == "csv":
        frame = pd.read_csv(uploaded_file)

    elif extension in ("xlsx", "xls", "ods"):
        frame = pd.read_excel(uploaded_file)

    elif extension == "json":
        frame = pd.read_json(uploaded_file)

    elif extension in ("jsonl", "ndjson"):
        frame = pd.read_json(uploaded_file, lines=True)

    elif extension == "tsv":
        frame = pd.read_csv(uploaded_file, sep="\\t")

    elif extension == "txt":
        # Detect common comma, tab, semicolon or pipe separators.
        frame = pd.read_csv(uploaded_file, sep=None, engine="python")

    elif extension == "parquet":
        frame = pd.read_parquet(uploaded_file)
