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
groq_api_key = os.getenv("GROQ_API_KEY")
client = Groq(api_key=groq_api_key) if groq_api_key else None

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

    else:
        raise ValueError("This file format is not supported.")

    return frame


def validate_dataset(frame):
    """
    Check that the uploaded file is a real, non-empty farm dataset
    with all required columns and valid values.
    """
    if not isinstance(frame, pd.DataFrame):
        raise ValueError("The uploaded file does not contain a tabular dataset.")

    if frame.empty or len(frame.columns) == 0:
        raise ValueError("The uploaded dataset is empty. Please upload a dataset with records.")

    # Normalize header case and surrounding spaces.
    frame.columns = [str(column).strip().lower() for column in frame.columns]

    if len(set(frame.columns)) != len(frame.columns):
        raise ValueError("The dataset contains duplicate column names.")

    missing_columns = [column for column in required_columns if column not in frame.columns]
    if missing_columns:
        raise ValueError(
            "This is not a valid crop-yield dataset. Missing required columns: "
            + ", ".join(missing_columns)
        )

    # Keep the required columns and any additional columns supplied by the user.
    # Reject blank values in required text fields.
    text_columns = ["farm_id", "district", "crop", "season"]
    for column in text_columns:
        frame[column] = frame[column].astype("string").str.strip()
        if frame[column].isna().any() or frame[column].eq("").any():
            raise ValueError(
                f"The required column '{column}' contains empty values. "
                "Please fill them before uploading."
            )

    # Numeric columns must contain valid, finite, non-negative numbers.
    numeric_columns = ["rainfall_mm", "fertilizer_kg", "yield_qtl"]
    for column in numeric_columns:
        original = frame[column]
        converted = pd.to_numeric(original, errors="coerce")

        invalid = converted.isna() | ~converted.map(
            lambda value: math.isfinite(float(value)) if pd.notna(value) else False
        )
        if invalid.any():
            raise ValueError(
                f"The column '{column}' contains blank or non-numeric values. "
                "Please correct the dataset and upload it again."
            )

        if (converted < 0).any():
            raise ValueError(
                f"The column '{column}' contains negative values. "
                "Please correct the dataset and upload it again."
            )

        frame[column] = converted

    if frame.empty:
        raise ValueError("The uploaded dataset has no usable records.")

    return frame


uploaded_file = st.file_uploader(
    "Upload Farm Dataset",
    type=SUPPORTED_FORMATS,
    help=(
        "Supported formats: CSV, Excel (.xlsx, .xls), JSON, JSON Lines "
        "(.jsonl, .ndjson), TSV, TXT, Parquet and ODS. "
        "The file must contain the seven required crop-yield columns."
    )
)

try:
    if uploaded_file is not None:
        data = read_dataset(uploaded_file)
        data = validate_dataset(data)
        st.success(
            f"Successfully uploaded and validated "
            f"{uploaded_file.name} ({len(data)} records)."
        )
    else:
        data = pd.read_csv("data/crop_yield.csv")
        data = validate_dataset(data)
        st.info("Currently showing the sample CSV dataset.")

except FileNotFoundError:
    st.error(
        "No dataset has been uploaded and the sample file "
        "'data/crop_yield.csv' was not found. Please upload a valid dataset."
    )
    st.stop()

except Exception as error:
    st.error(f"Dataset upload failed: {error}")
    st.info(
        "Check that your file is not empty, uses a supported format, "
        "and contains all required crop-yield columns with valid values."
    )
    st.stop()

# AGRICULTURE OVERVIEW
st.subheader("Agriculture Overview")
col1, col2, col3 = st.columns(3)
col1.metric("Total Farms", len(data))
col2.metric("Total Districts", data["district"].nunique())
col3.metric("Crop Types", data["crop"].nunique())

st.divider()

# AVERAGE CROP YIELD BY DISTRICT
st.subheader("Average Crop Yield by District")
st.bar_chart(data.groupby("district")["yield_qtl"].mean())

st.divider()

# CROP DISTRIBUTION
st.subheader("Crop Distribution")
st.bar_chart(data["crop"].value_counts())

st.divider()

# FARM DATASET
st.subheader("Farm Dataset")
st.dataframe(data, use_container_width=True)
st.success(f"Successfully loaded {len(data)} farm records!")

# LOW YIELD FARM IDENTIFICATION
st.divider()
st.subheader("⚠️ Low Yield Farm Identification")

district_options = sorted(data["district"].dropna().unique().tolist())
if not district_options:
    st.warning("No district information is available in the dataset.")
    st.stop()

selected_district = st.selectbox("Select District", district_options)
district_data = data[data["district"] == selected_district].copy()

average_yield = district_data["yield_qtl"].mean()
threshold = average_yield * 0.80
low_yield_farms = district_data[
    district_data["yield_qtl"] < threshold
].copy()

col1, col2, col3 = st.columns(3)
col1.metric("District Average", f"{average_yield:.2f} qtl")
col2.metric("Low Yield Limit", f"{threshold:.2f} qtl")
col3.metric("Low Yield Farms", len(low_yield_farms))

st.subheader("Low Yield Farm Records")
if not low_yield_farms.empty:
    st.warning("Some farms have low crop yield.")
    st.dataframe(low_yield_farms, use_container_width=True)
else:
    st.success("No low yield farms found in this district!")

# CROP-WISE YIELD ANALYSIS
st.divider()
st.header("🌾 Crop-wise Yield Analysis")
st.bar_chart(data.groupby("crop")["yield_qtl"].mean())

crop_options = sorted(data["crop"].dropna().unique().tolist())
if crop_options:
    selected_crop = st.selectbox(
        "Select a Crop", crop_options, key="crop_analysis"
    )
    crop_data = data[data["crop"] == selected_crop].copy()
    avg_crop_yield = crop_data["yield_qtl"].mean()

    col1, col2 = st.columns(2)
    col1.metric("Selected Crop", selected_crop)
    col2.metric("Average Yield", f"{avg_crop_yield:.2f} qtl")

    st.subheader("Selected Crop Farm Records")
    st.dataframe(crop_data, use_container_width=True)

# RAINFALL AND FERTILIZER ANALYSIS
st.divider()
st.header("🌧️ Rainfall and Fertilizer Analysis")

st.subheader("Rainfall vs Crop Yield")
st.scatter_chart(data, x="rainfall_mm", y="yield_qtl", color="crop")

st.subheader("Fertilizer Usage vs Crop Yield")
st.scatter_chart(data, x="fertilizer_kg", y="yield_qtl", color="crop")

average_rainfall = data["rainfall_mm"].mean()
average_fertilizer = data["fertilizer_kg"].mean()
col1, col2 = st.columns(2)
col1.metric("Average Rainfall", f"{average_rainfall:.2f} mm")
col2.metric("Average Fertilizer", f"{average_fertilizer:.2f} kg")

# GROQ AI CONNECTION TEST
st.divider()
st.subheader("Groq AI Connection Test")

if st.button("Test Groq Connection"):
    if client is None:
        st.error("API key not found. Please check your .env file.")
    else:
        try:
            response = client.chat.completions.create(
                model="openai/gpt-oss-120b",
                messages=[{
                    "role": "user",
                    "content": "Reply only: Groq connection successful"
                }]
            )
            st.success(response.choices[0].message.content)
        except Exception as e:
            st.error(f"Connection failed: {e}")

# AI CROP ADVISORY
st.divider()
st.header("🌾 AI Crop Advisory")

if not low_yield_farms.empty:
    selected_farm_id = st.selectbox(
        "Select a Low Yield Farm",
        low_yield_farms["farm_id"].tolist()
    )

    if st.button("Generate English and Tamil Advisory"):
        farm = low_yield_farms[
            low_yield_farms["farm_id"] == selected_farm_id
        ].iloc[0]

        prompt = f"""
You are an agricultural data advisory assistant.
Analyse only the following farm data.

Farm ID: {farm['farm_id']}
District: {farm['district']}
Crop: {farm['crop']}
Season: {farm['season']}
Rainfall: {farm['rainfall_mm']} mm
Fertilizer: {farm['fertilizer_kg']} kg per acre
Farm Yield: {farm['yield_qtl']} quintals per acre
District Average Yield: {average_yield:.2f} quintals per acre

The farm is below 80% of the district average.

Provide:
1. ENGLISH ADVISORY: Explain the data in simple English. Do not claim definite causes.
2. TAMIL ADVISORY: Translate into clear, natural Tamil.
3. QUESTIONS TO ASK THE FARMER: Give 4 useful questions in English and Tamil.

Rules:
- Use only the supplied data.
- Do not invent facts.
- Do not recommend pesticides or chemical doses.
- Use cautious wording such as "data suggests".
- Mention that local agricultural experts should verify any action.
"""

        if client is None:
            st.error("API key not found. Please check your .env file.")
        else:
            try:
                with st.spinner("Generating your crop advisory..."):
                    response = client.chat.completions.create(
                        model="openai/gpt-oss-120b",
                        messages=[{"role": "user", "content": prompt}]
                    )
                    advisory = response.choices[0].message.content

                    if advisory and advisory.strip():
                        st.markdown(advisory)
                    else:
                        st.warning("The AI returned an empty response.")
            except Exception as e:
                st.error(f"Unable to generate advisory: {e}")
else:
    st.info("No low-yield farms found in the selected district.")

# DYNAMIC, DISTRICT-WISE RAINFALL SEARCH
st.divider()
st.header("🌧️ Dynamic Rainfall Search")
st.write(
    "Ask about any rainfall amount. Mention a district to see "
    "results for that district only."
)

question = st.text_input(
    "Ask your rainfall question",
    placeholder="Example: Chennai rainfall below 500 mm",
    key="rainfall_question"
)

if question:
    q = question.lower()
    numbers = re.findall(r"\d+(?:\.\d+)?", q)
    result = None
    operation_message = ""

    if ("between" in q or "from" in q) and len(numbers) >= 2:
        low, high = float(numbers[0]), float(numbers[1])
        if low > high:
            low, high = high, low
        result = data[data["rainfall_mm"].between(low, high)].copy()
        operation_message = f"rainfall between {low:g} mm and {high:g} mm"

    elif any(term in q for term in ["above", "greater", "over", "more than"]):
        if numbers:
            value = float(numbers[0])
            result = data[data["rainfall_mm"] > value].copy()
            operation_message = f"rainfall above {value:g} mm"

    elif any(term in q for term in ["below", "less than", "under"]):
        if numbers:
            value = float(numbers[0])
            result = data[data["rainfall_mm"] < value].copy()
            operation_message = f"rainfall below {value:g} mm"

    elif any(term in q for term in ["equal", "exactly"]):
        if numbers:
            value = float(numbers[0])
            result = data[data["rainfall_mm"] == value].copy()
            operation_message = f"rainfall equal to {value:g} mm"

    if result is None:
        st.warning(
            "Include a rainfall value and a condition, for example "
            "'above 500', 'below 300', or 'between 400 and 800'."
        )
    else:
        # Detect a district name in the question.
        district_names = data["district"].dropna().unique().tolist()
        selected_query_district = None

        for district in sorted(
            district_names,
            key=lambda item: len(str(item)),
            reverse=True
        ):
            pattern = r"\b" + re.escape(str(district).strip()) + r"\b"
            if re.search(pattern, question, flags=re.IGNORECASE):
                selected_query_district = district
                break

        # If a district was mentioned, keep only that district's rows.
        if selected_query_district is not None:
            result = result[
                result["district"].astype(str).str.strip().str.casefold()
                == str(selected_query_district).strip().casefold()
            ]
            st.subheader(f"Results for {selected_query_district}")
        else:
            st.subheader("Results for all matching districts")

        if result.empty:
            suffix = (
                f" in {selected_query_district}"
                if selected_query_district is not None else ""
            )
            st.warning(f"No records found for {operation_message}{suffix}.")
        else:
            st.success(f"Found {len(result)} matching farm record(s).")

            st.subheader("📍 Matching Districts")
            matching_districts = result["district"].dropna().unique().tolist()
            st.write(", ".join(map(str, matching_districts)))

            st.subheader("🌾 Crops in Matching Records")
            matching_crops = result["crop"].dropna().unique().tolist()
            st.write(", ".join(map(str, matching_crops)))

            st.subheader("📊 Matching Rainfall Records")
            st.dataframe(result, use_container_width=True)
