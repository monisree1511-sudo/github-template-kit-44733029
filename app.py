import json
import os
import re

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

# LOAD DATASET
required_columns = [
    "farm_id", "district", "crop", "season",
    "rainfall_mm", "fertilizer_kg", "yield_qtl"
]

uploaded_file = st.file_uploader("Upload Farm Dataset (CSV)", type=["csv"])

try:
    if uploaded_file is not None:
        data = pd.read_csv(uploaded_file)
        st.success("Uploaded CSV file successfully!")
    else:
        data = pd.read_csv("data/crop_yield.csv")
        st.info("Currently showing the sample dataset.")

    data.columns = data.columns.str.strip()

    missing_columns = [c for c in required_columns if c not in data.columns]
    if missing_columns:
        st.error(f"Missing required columns: {', '.join(missing_columns)}")
        st.stop()

    if data.empty:
        st.warning("The dataset is empty.")
        st.stop()

    for column in ["rainfall_mm", "fertilizer_kg", "yield_qtl"]:
        data[column] = pd.to_numeric(data[column], errors="coerce")

except Exception as e:
    st.error(f"Unable to read CSV file: {e}")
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
# DYNAMIC ALL-COLUMN FARM DATA SEARCH
st.divider()
st.header("🤖 Dynamic Farm Data Search")

st.write(
    "Ask any question about your farm dataset in simple English. "
    "You can combine season, crop, district, rainfall, fertilizer, "
    "yield and other available columns in one question."
)

question = st.text_input(
    "Ask your question",
    placeholder=(
        "Example: Rabi rainfall above 500 and "
        "fertilizer between 70 and 90"
    ),
    key="dynamic_farm_question"
)


def interpret_question(question, dataframe):
    """
    Use Groq AI to convert a natural-language question
    into filters and optional calculations.
    """

    columns = dataframe.columns.tolist()

    numeric_columns = dataframe.select_dtypes(
        include=["number"]
    ).columns.tolist()

    categorical_values = {}

    for column in columns:
        if column not in numeric_columns:
            values = (
                dataframe[column]
                .dropna()
                .astype(str)
                .unique()
                .tolist()
            )
            categorical_values[column] = values[:50]

    prompt = f"""
You are a farm dataset query interpreter.

Convert the user's question into a valid JSON query.

AVAILABLE DATASET COLUMNS:
{json.dumps(columns)}

NUMERIC COLUMNS:
{json.dumps(numeric_columns)}

AVAILABLE CATEGORY VALUES:
{json.dumps(categorical_values, default=str)}

USER QUESTION:
{question}

RETURN ONLY VALID JSON in this exact structure:

{{
    "filters": [
        {{
            "column": "season",
            "operator": "contains",
            "value": "rabi"
        }},
        {{
            "column": "rainfall_mm",
            "operator": "gt",
            "value": 500
        }},
        {{
            "column": "fertilizer_kg",
            "operator": "between",
            "value": [70, 90]
        }}
    ],
    "aggregation": "records",
    "target_column": null,
    "group_by": []
}}

IMPORTANT RULES:

1. Understand the user's question naturally.
2. Use ONLY the available dataset columns.
3. Never invent column names.
4. Match user terms to the correct columns.
5. Season names such as Rabi and Kharif must
   match the season column.
6. Crop names must match the crop column.
7. District names must match the district column.
8. Rainfall means rainfall_mm.
9. Fertilizer means fertilizer_kg.
10. Yield means yield_qtl.
11. If the user says above, greater than or over,
    use operator "gt".
12. If the user says below, less than or under,
    use operator "lt".
13. If the user says at least or minimum,
    use operator "gte".
14. If the user says at most or maximum,
    use operator "lte".
15. If the user says between 70 and 90 or 70 to 90,
    use operator "between" and value [70, 90].
16. If the user says exactly, use operator "eq".
17. If the user mentions multiple conditions,
    include ALL conditions in the filters list.
18. Combine multiple filters using AND.
19. Do not add filters for columns the user
    did not mention.
20. For normal record searches use aggregation "records".
21. For how many/count questions use "count".
22. For average questions use "mean".
23. For total/sum questions use "sum".
24. For highest questions use "max".
25. For lowest questions use "min".
26. For mean, sum, max and min, identify the
    correct target_column.
27. If the user requests results grouped by season,
    crop or district, add the relevant column to group_by.
28. If the question cannot be understood, return
    an empty filters list.

VALID OPERATORS:
eq, contains, gt, gte, lt, lte, between

VALID AGGREGATIONS:
records, count, mean, sum, max, min

Return JSON only. No explanations outside JSON.
"""

    response = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0
    )

    answer = response.choices[0].message.content.strip()

    # Remove optional Markdown code fences
    answer = re.sub(
        r"^```(?:json)?\s*|\s*```$",
        "",
        answer
    )

    return json.loads(answer)


def apply_filters(dataframe, filters):
    """
    Apply all AI-generated filters to the actual dataset.
    """

    result = dataframe.copy()

    valid_operators = [
        "eq", "contains", "gt", "gte",
        "lt", "lte", "between"
    ]

    for item in filters:

        column = item.get("column")
        operator = item.get("operator")
        value = item.get("value")

        if column not in result.columns:
            raise ValueError(
                f"Invalid dataset column: {column}"
            )

        if operator not in valid_operators:
            raise ValueError(
                f"Invalid filter operator: {operator}"
            )

        series = result[column]

        if operator == "contains":

            mask = series.astype(str).str.contains(
                str(value),
                case=False,
                na=False,
                regex=False
            )

        elif operator == "eq":

            if pd.api.types.is_numeric_dtype(series):
                mask = pd.to_numeric(
                    series, errors="coerce"
                ) == float(value)
            else:
                mask = (
                    series.astype(str).str.strip().str.casefold()
                    == str(value).strip().casefold()
                )

        elif operator in ["gt", "gte", "lt", "lte", "between"]:

            numeric_series = pd.to_numeric(
                series, errors="coerce"
            )

            if operator == "between":

                if not isinstance(value, list) or len(value) != 2:
                    raise ValueError(
                        "Between operator requires two values."
                    )

                low = float(value[0])
                high = float(value[1])

                if low > high:
                    low, high = high, low

                mask = numeric_series.between(
                    low, high, inclusive="both"
                )

            elif operator == "gt":
                mask = numeric_series > float(value)

            elif operator == "gte":
                mask = numeric_series >= float(value)

            elif operator == "lt":
                mask = numeric_series < float(value)

            elif operator == "lte":
                mask = numeric_series <= float(value)

        result = result[mask].copy()

    return result


def show_query_results(result, query):
    """
    Display matching records and requested calculations.
    """

    aggregation = query.get("aggregation", "records")
    target_column = query.get("target_column")
    group_by = query.get("group_by", [])

    st.subheader("📊 Search Results")

    if result.empty:
        st.warning(
            "No matching farm records found for your question."
        )
        return

    st.success(
        f"Successfully found {len(result)} matching farm records!"
    )

    # Display actual matching records
    st.subheader("Matching Farm Records")
    st.dataframe(
        result,
        use_container_width=True
    )

    # Display matching information
    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Matching Farms",
        len(result)
    )

    if "district" in result.columns:
        col2.metric(
            "Districts",
            result["district"].nunique()
        )

    if "crop" in result.columns:
        col3.metric(
            "Crop Types",
            result["crop"].nunique()
        )

    # Validate group-by columns
    group_by = [
        column for column in group_by
        if column in result.columns
    ]

    # COUNT
    if aggregation == "count":

        if group_by:
            summary = (
                result.groupby(group_by, dropna=False)
                .size()
                .reset_index(name="farm_count")
            )

            st.subheader("Farm Count Analysis")
            st.dataframe(
                summary,
                use_container_width=True
            )

        else:
            st.metric(
                "Total Matching Records",
                len(result)
            )

    # MEAN, SUM, MAX, MIN
    elif aggregation in ["mean", "sum", "max", "min"]:

        if (
            target_column not in result.columns
            or not pd.api.types.is_numeric_dtype(
                result[target_column]
            )
        ):
            st.warning(
                "The requested calculation column "
                "is not available or is not numeric."
            )
            return

        if group_by:

            summary = (
                result.groupby(group_by)[target_column]
                .agg(aggregation)
                .reset_index()
            )

            st.subheader(
                f"{aggregation.title()} {target_column} Analysis"
            )

            st.dataframe(
                summary,
                use_container_width=True
            )

            st.bar_chart(
                summary.set_index(group_by)[target_column]
            )

        else:

            value = getattr(
                result[target_column],
                aggregation
            )()

            st.metric(
                f"{aggregation.title()} {target_column}",
                f"{value:.2f}"
            )

    # Additional crop and season information
    if "season" in result.columns:
        st.subheader("🌱 Matching Seasons")
        st.write(
            ", ".join(
                result["season"]
                .dropna()
                .astype(str)
                .unique()
                .tolist()
            )
        )

    if "crop" in result.columns:
        st.subheader("🌾 Matching Crops")
        st.write(
            ", ".join(
                result["crop"]
                .dropna()
                .astype(str)
                .unique()
                .tolist()
            )
        )

    if "district" in result.columns:
        st.subheader("📍 Matching Districts")
        st.write(
            ", ".join(
                result["district"]
                .dropna()
                .astype(str)
                .unique()
                .tolist()
            )
        )


# PROCESS USER QUESTION

if question:

    if client is None:

        st.error(
            "Groq API key not found. "
            "Please configure your GROQ_API_KEY in the .env file."
        )

    else:

        try:

            with st.spinner(
                "Understanding your question and searching all farm records..."
            ):

                query = interpret_question(
                    question,
                    data
                )

                filters = query.get("filters", [])

                if not isinstance(filters, list):
                    raise ValueError(
                        "AI returned an invalid filter format."
                    )

                if not filters:
                    st.warning(
                        "I could not identify the conditions. "
                        "Please ask a clearer question using "
                        "your dataset columns."
                    )

                else:

                    # Apply all requested conditions
                    filtered_data = apply_filters(
                        data,
                        filters
                    )

                    # Show interpreted conditions
                    st.subheader("🔍 Conditions Identified")

                    for item in filters:

                        st.write(
                            f"**{item['column']}** "
                            f"— {item['operator']} "
                            f"— {item['value']}"
                        )

                    # Display matching data and calculations
                    show_query_results(
                        filtered_data,
                        query
                    )

        except json.JSONDecodeError:

            st.error(
                "Unable to understand the AI response. "
                "Please try asking your question again."
            )

        except Exception as e:

            st.error(
                f"Unable to process your question: {e}"
            )
