# CropYield AI

AI-powered crop yield analysis and advisory using Python, Streamlit, Pandas and Groq.

## Setup

1. Install Python 3.10 or newer.
2. Open a terminal in this folder.
3. Install dependencies:

   ```bash
   python -m pip install -r requirements.txt
   ```

4. Start the app:

   ```bash
   python -m streamlit run app.py
   ```

5. Open **Dataset Upload** in the app and upload a dataset.

## Supported dataset formats

- CSV (`.csv`)
- Excel (`.xlsx`, `.xls`)
- JSON (`.json`)
- TSV (`.tsv`)
- Delimited text (`.txt`)

## Required columns

The uploaded dataset must contain these exact column names:

`farm_id`, `district`, `crop`, `season`, `rainfall_mm`, `fertilizer_kg`, `yield_qtl`

## Groq API key

The dashboard and dataset analysis can be used without a Groq key. AI-powered advisory and natural-language question interpretation require `GROQ_API_KEY`.

Create a `.env` file in this folder and add:

```text
GROQ_API_KEY=put_your_own_key_here
```

Do not upload `.env` to GitHub. Never share your API key.

## Run the project

1. Open this folder in Visual Studio Code.
2. Open the VS Code terminal in this folder.
3. Install dependencies: `python -m pip install -r requirements.txt`
4. Start the app: `python -m streamlit run app.py`

The app includes a sample dataset at `data/crop_yield.csv`. It supports CSV, Excel, JSON, JSON Lines, TSV, TXT, Parquet, and ODS uploads. Uploaded datasets must contain the required crop-yield columns; empty or invalid datasets are rejected.

If you use the Groq AI feature, add your API key to a local `.env` file. Do not upload `.env` or share your API key.
