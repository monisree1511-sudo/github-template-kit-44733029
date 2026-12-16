import os
import re
from pathlib import Path
from io import BytesIO

import pandas as pd
import streamlit as st
from dotenv import load_dotenv
from groq import Groq

# ============================================================
# CROP YIELD ADVISORY ASSISTANT - COMPLETE ENGLISH / TAMIL APP
# ===============================================================
st.set_page_config(
    page_title="Crop Yield Advisory Assistant",
    page_icon="🌾",
    layout="wide",
    initial_sidebar_state="expanded",
)

APP_DIR = Path(__file__).resolve().parent
load_dotenv(APP_DIR / ".env", override=False)

API_KEY = os.getenv("GROQ_API_KEY", "").strip()
CHAT_MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b").strip()
TRANSCRIPTION_MODEL = os.getenv(
    "GROQ_TRANSCRIPTION_MODEL", "whisper-large-v3-turbo"
).strip()
client = Groq(api_key=API_KEY) if API_KEY else None

# -------------------- LANGUAGE / TRANSLATIONS --------------------
LANGUAGES = ["English", "தமிழ்"]

CROP_TA = {
    "Rice": "நெல்", "Paddy": "நெல்", "Groundnut": "நிலக்கடலை",
    "Cotton": "பருத்தி", "Millet": "சிறுதானியம்",
    "Maize": "மக்காச்சோளம்", "Sugarcane": "கரும்பு",
    "Wheat": "கோதுமை", "Ragi": "கேழ்வரகு",
    "Finger Millet": "கேழ்வரகு", "Sorghum": "சோளம்",
    "Jowar": "சோளம்", "Blackgram": "உளுந்து",
    "Black Gram": "உளுந்து", "Greengram": "பாசிப்பயறு",
    "Green Gram": "பாசிப்பயறு", "Redgram": "துவரை",
    "Pigeon Pea": "துவரை", "Banana": "வாழை",
    "Coconut": "தேங்காய்", "Turmeric": "மஞ்சள்",
    "Chilli": "மிளகாய்", "Chili": "மிளகாய்",
    "Onion": "வெங்காயம்", "Tomato": "தக்காளி",
    "Potato": "உருளைக்கிழங்கு", "Soybean": "சோயாபீன்",
    "Sunflower": "சூரியகாந்தி", "Sesame": "எள்",
    "Mustard": "கடுகு", "Barley": "பார்லி",
    "Papaya": "பப்பாளி", "Mango": "மாம்பழம்",
    "Tapioca": "மரவள்ளிக்கிழங்கு", "Cassava": "மரவள்ளிக்கிழங்கு",
}

DISTRICT_TA = {
    "Chennai": "சென்னை", "Madurai": "மதுரை",
    "Coimbatore": "கோயம்புத்தூர்", "Salem": "சேலம்",
    "Tiruchirappalli": "திருச்சிராப்பள்ளி", "Trichy": "திருச்சி",
    "Thanjavur": "தஞ்சாவூர்", "Erode": "ஈரோடு",
    "Tirunelveli": "திருநெல்வேலி", "Vellore": "வேலூர்",
    "Kanchipuram": "காஞ்சிபுரம்", "Tiruvallur": "திருவள்ளூர்",
    "Dindigul": "திண்டுக்கல்", "Virudhunagar": "விருதுநகர்",
    "Thoothukudi": "தூத்துக்குடி", "Tuticorin": "தூத்துக்குடி",
    "Cuddalore": "கடலூர்", "Villupuram": "விழுப்புரம்",
    "Namakkal": "நாமக்கல்", "Krishnagiri": "கிருஷ்ணகிரி",
    "Dharmapuri": "தர்மபுரி", "Tiruppur": "திருப்பூர்",
    "Karur": "கரூர்", "Perambalur": "பெரம்பலூர்",
    "Ariyalur": "அரியலூர்", "Nagapattinam": "நாகப்பட்டினம்",
    "Tiruvarur": "திருவாரூர்", "Ramanathapuram": "ராமநாதபுரம்",
    "Sivaganga": "சிவகங்கை", "Nilgiris": "நீலகிரி",
    "The Nilgiris": "நீலகிரி",
}

SEASON_TA = {
    "Kharif": "காரிப் பருவம்", "Rabi": "ரபி பருவம்",
    "Zaid": "சாயத் பருவம்", "Summer": "கோடைக்காலம்",
    "Winter": "குளிர்காலம்", "Monsoon": "மழைக்காலம்",
    "Autumn": "இலையுதிர் காலம்",
}

COLUMN_TA = {
    "farm_id": "பண்ணை எண்",
    "district": "மாவட்டம்",
    "crop": "பயிர்",
    "season": "பருவம்",
    "rainfall_mm": "மழையளவு (மிமீ)",
    "fertilizer_kg": "உர அளவு (கிலோ)",
    "yield_qtl": "மகசூல் (குவிண்டால்)",
    "Farm_Records": "பண்ணைப் பதிவுகள்",
    "Crop_Types": "பயிர் வகைகள்",
    "Districts": "மாவட்டங்கள்",
    "Average_Yield_qtl": "சராசரி மகசூல் (குவிண்டால்)",
    "Total_Yield_qtl": "மொத்த மகசூல் (குவிண்டால்)",
    "Average_Rainfall_mm": "சராசரி மழையளவு (மிமீ)",
    "Average_Fertilizer_kg": "சராசரி உர அளவு (கிலோ)",
    "District_Crop_Average_qtl": "மாவட்டம்-பயிர் சராசரி",
    "Low_Yield_Threshold_qtl": "குறைந்த மகசூல் வரம்பு",
    "Yield_Gap_qtl": "மகசூல் வித்தியாசம்",
}

def is_tamil():
    return st.session_state.get("app_language", "English") == "தமிழ்"

def tr(english, tamil):
    return tamil if is_tamil() else english

def translate_value(value, category):
    """Translate a known dataset category value for Tamil display."""
    if not is_tamil() or pd.isna(value):
        return str(value)
    dictionaries = {
        "crop": CROP_TA,
        "district": DISTRICT_TA,
        "season": SEASON_TA,
    }
    raw = str(value).strip()
    mapping = dictionaries.get(category, {})
    # Case-insensitive lookup also supports inconsistent capitalization.
    lookup = {str(k).casefold(): v for k, v in mapping.items()}
    return lookup.get(raw.casefold(), raw)

def display_frame(frame):
    """Return a display-only copy with Tamil category values and headings."""
    result = frame.copy()
    if is_tamil():
        for column in ("district", "crop", "season"):
            if column in result.columns:
                result[column] = result[column].map(
                    lambda value: translate_value(value, column)
                )
        result = result.rename(columns=COLUMN_TA)
    return result

def translated_series(series, category):
    result = series.copy()
    if is_tamil():
        result.index = [translate_value(v, category) for v in result.index]
    return result

# -------------------- STYLING --------------------
st.markdown("""
<style>
.stApp {background:#f4f8f3}
.block-container {max-width:1500px;padding-top:1.25rem;padding-bottom:2rem}
.hero {background:linear-gradient(112deg,#103b29,#176044 62%,#2c8056);
       padding:25px 30px;border-radius:18px;color:#fff;margin-bottom:18px}
.hero h1 {color:white;font-size:2.1rem;margin:0 0 7px 0}
.hero p {color:#e5f2e8;margin:0;font-size:1rem}
div[data-testid="stMetric"] {background:white;border:1px solid #e0e9e0;
       border-radius:14px;padding:13px 15px}
div[data-testid="stMetricLabel"] {color:#52685a}
div[data-testid="stMetricValue"] {color:#17442e}
div[data-testid="stTabs"] button {font-weight:600}
.help-card {background:#fff;border:1px solid #dfe9df;border-left:4px solid #27804e;
       padding:13px 16px;border-radius:10px;margin:8px 0}
</style>
""", unsafe_allow_html=True)

# -------------------- DATASET FORMAT --------------------
REQUIRED = [
    "farm_id", "district", "crop", "season",
    "rainfall_mm", "fertilizer_kg", "yield_qtl",
]
NUMERIC = ["rainfall_mm", "fertilizer_kg", "yield_qtl"]

def read_dataset(file_obj, filename):
    extension = Path(filename).suffix.lower()
    file_obj.seek(0)
    if extension == ".csv":
        frame = pd.read_csv(file_obj)
    elif extension in (".xlsx", ".xls"):
        frame = pd.read_excel(file_obj)
    elif extension == ".json":
        frame = pd.read_json(file_obj)
    else:
        raise ValueError(tr(
            "Supported files: CSV, XLSX, XLS and JSON.",
            "ஆதரிக்கப்படும் கோப்புகள்: CSV, XLSX, XLS மற்றும் JSON."
        ))

    if frame.empty:
        raise ValueError(tr(
            "The uploaded dataset is empty.",
            "பதிவேற்றிய தரவுத்தொகுப்பு காலியாக உள்ளது."
        ))

    frame.columns = [str(col).strip().lower() for col in frame.columns]
    missing = [col for col in REQUIRED if col not in frame.columns]
    if missing:
        raise ValueError(
            tr("Missing required columns: ", "தேவையான பத்திகள் இல்லை: ")
            + ", ".join(missing)
        )

    for col in ("farm_id", "district", "crop", "season"):
        frame[col] = frame[col].astype("string").str.strip().replace("", pd.NA)
    for col in NUMERIC:
        frame[col] = pd.to_numeric(frame[col], errors="coerce")

    invalid = frame[REQUIRED].isna().any(axis=1)
    skipped = int(invalid.sum())
    frame = frame.loc[~invalid].copy()

    if frame.empty:
        raise ValueError(tr(
            "No complete valid records were found.",
            "முழுமையான சரியான பதிவுகள் எதுவும் கிடைக்கவில்லை."
        ))
    if (frame[NUMERIC] < 0).any().any():
        raise ValueError(tr(
            "Rainfall, fertilizer and yield values cannot be negative.",
            "மழையளவு, உர அளவு மற்றும் மகசூல் மதிப்புகள் எதிர்மறையாக இருக்கக்கூடாது."
        ))
    return frame, skipped

def sample_data():
    rows = [
        [101, "Chennai", "Rice", "Kharif", 620, 82, 18.5],
        [102, "Chennai", "Groundnut", "Rabi", 430, 75, 12.2],
        [103, "Chennai", "Rice", "Rabi", 510, 90, 14.0],
        [104, "Madurai", "Cotton", "Kharif", 710, 88, 16.8],
        [105, "Madurai", "Rice", "Rabi", 390, 68, 10.5],
        [106, "Madurai", "Millet", "Kharif", 560, 72, 13.4],
        [107, "Coimbatore", "Sugarcane", "Kharif", 840, 95, 32.0],
        [108, "Coimbatore", "Cotton", "Rabi", 460, 78, 11.8],
        [109, "Salem", "Maize", "Kharif", 680, 85, 20.1],
        [110, "Salem", "Groundnut", "Rabi", 520, 70, 9.8],
        [111, "Tiruchirappalli", "Rice", "Kharif", 750, 92, 24.0],
        [112, "Tiruchirappalli", "Millet", "Rabi", 340, 65, 8.7],
    ]
    return pd.DataFrame(rows, columns=REQUIRED)

# -------------------- SIDEBAR / LANGUAGE --------------------
st.sidebar.title("🌱 " + tr("Farm Intelligence", "விவசாயத் தகவல் மையம்"))
st.sidebar.caption(tr(
    "Simple tools for understanding farm production.",
    "பண்ணை உற்பத்தியை எளிதாகப் புரிந்துகொள்ளும் கருவிகள்."
))

st.sidebar.selectbox(
    "Language / மொழி",
    LANGUAGES,
    index=0,
    key="app_language",
)
st.sidebar.success(tr("Language: English", "மொழி: தமிழ்"))

st.markdown(
    f"""
    <div class="hero">
      <h1>🌾 {tr("Crop Yield Advisory Assistant", "பயிர் மகசூல் ஆலோசனை உதவியாளர்")}</h1>
      <p>{tr("Understand production, compare crop yields and find farms that may need attention.",
              "உற்பத்தியைப் புரிந்துகொள்ளுங்கள், பயிர் மகசூலை ஒப்பிடுங்கள், கூடுதல் கவனம் தேவைப்படும் பண்ணைகளைக் கண்டறியுங்கள்.")}</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# -------------------- DATA UPLOAD --------------------
st.sidebar.subheader(tr(
    "1. Upload your farm data",
    "1. உங்கள் பண்ணைத் தரவைப் பதிவேற்றுங்கள்"
))
uploaded = st.sidebar.file_uploader(
    tr("Choose a dataset", "தரவுத்தொகுப்பைத் தேர்ந்தெடுக்கவும்"),
    type=["csv", "xlsx", "xls", "json"],
    help=tr(
        "Required columns: farm_id, district, crop, season, rainfall_mm, fertilizer_kg, yield_qtl",
        "தேவையான பத்திகள்: farm_id, district, crop, season, rainfall_mm, fertilizer_kg, yield_qtl"
    ),
)

if uploaded is not None:
    try:
        data, skipped_rows = read_dataset(uploaded, uploaded.name)
        st.sidebar.success(tr(
            f"{len(data):,} valid records loaded",
            f"{len(data):,} சரியான பதிவுகள் ஏற்றப்பட்டன"
        ))
        if skipped_rows:
            st.sidebar.warning(tr(
                f"{skipped_rows} incomplete rows skipped",
                f"{skipped_rows} முழுமையற்ற வரிகள் தவிர்க்கப்பட்டன"
            ))
    except Exception as error:
        st.error(
            tr("Dataset upload failed: ", "தரவுத்தொகுப்பைப் பதிவேற்ற முடியவில்லை: ")
            + str(error)
        )
        st.info(tr(
            "Please check the required column names and data values.",
            "தேவையான பத்திகளின் பெயர்கள் மற்றும் தரவு மதிப்புகளைச் சரிபார்க்கவும்."
        ))
        st.stop()
else:
    sample_path = APP_DIR / "data" / "crop_yield.csv"
    try:
        if sample_path.exists():
            data, skipped_rows = read_dataset(
                BytesIO(sample_path.read_bytes()), "crop_yield.csv"
            )
        else:
            data, skipped_rows = sample_data(), 0
        st.sidebar.info(tr(
            "Sample data is being shown.",
            "மாதிரி தரவு காட்டப்படுகிறது."
        ))
    except Exception:
        data, skipped_rows = sample_data(), 0
        st.sidebar.info(tr(
            "Built-in sample data is being shown.",
            "உள்ளமைக்கப்பட்ட மாதிரி தரவு காட்டப்படுகிறது."
        ))

# -------------------- FILTERS --------------------
st.sidebar.divider()
st.sidebar.subheader(tr(
    "2. Choose what to view",
    "2. எதைப் பார்க்க வேண்டும் என்பதைத் தேர்ந்தெடுக்கவும்"
))

districts = sorted(data["district"].dropna().unique().tolist())
crops = sorted(data["crop"].dropna().unique().tolist())
seasons = sorted(data["season"].dropna().unique().tolist())

district_options = {
    translate_value(value, "district"): value for value in districts
}
crop_options = {
    translate_value(value, "crop"): value for value in crops
}
season_options = {
    translate_value(value, "season"): value for value in seasons
}

selected_district_labels = st.sidebar.multiselect(
    tr("District", "மாவட்டம்"),
    list(district_options.keys()),
    default=list(district_options.keys()),
)
selected_crop_labels = st.sidebar.multiselect(
    tr("Crop", "பயிர்"),
    list(crop_options.keys()),
    default=list(crop_options.keys()),
)
selected_season_labels = st.sidebar.multiselect(
    tr("Season", "பருவம்"),
    list(season_options.keys()),
    default=list(season_options.keys()),
)

selected_districts = [
    district_options[value] for value in selected_district_labels
]
selected_crops = [crop_options[value] for value in selected_crop_labels]
selected_seasons = [
    season_options[value] for value in selected_season_labels
]

df = data[
    data["district"].isin(selected_districts)
    & data["crop"].isin(selected_crops)
    & data["season"].isin(selected_seasons)
].copy()

if df.empty:
    st.warning(tr(
        "No records match these filters. Please change your selections.",
        "இந்தத் தேர்வுகளுக்குப் பொருந்தும் பதிவுகள் இல்லை. தேர்வுகளை மாற்றவும்."
    ))
    st.stop()

# -------------------- SIMPLE HOW-TO GUIDE --------------------
with st.expander(tr(
    "❔ How do I use this app?",
    "❔ இந்த செயலியை எப்படிப் பயன்படுத்துவது?"
), expanded=False):
    st.markdown(tr(
        """
        1. Upload your farm data file from the left side, or use the sample data.
        2. Choose a district, crop and season from the filters.
        3. Open **Production overview** to see the main results.
        4. Open **District & crop analysis** to compare yields.
        5. Open **Low production finder** to identify records below the benchmark and download them.
        6. Open **Ask the crop advisory** to type or record a question.
        """,
        """
        1. இடது பக்கத்தில் உங்கள் பண்ணைத் தரவுக் கோப்பைப் பதிவேற்றுங்கள் அல்லது மாதிரி தரவைப் பயன்படுத்துங்கள்.
        2. மாவட்டம், பயிர் மற்றும் பருவத்தைத் தேர்ந்தெடுக்கவும்.
        3. முக்கிய முடிவுகளைப் பார்க்க **உற்பத்தி மேலோட்டம்** பகுதியைத் திறக்கவும்.
        4. மகசூலை ஒப்பிட **மாவட்டம் மற்றும் பயிர் பகுப்பாய்வு** பகுதியைத் திறக்கவும்.
        5. குறைந்த மகசூல் பதிவுகளைக் கண்டறிந்து பதிவிறக்க **குறைந்த உற்பத்தி கண்டறிதல்** பகுதியைத் திறக்கவும்.
        6. கேள்வியைத் தட்டச்சு செய்ய அல்லது குரல் பதிவு செய்ய **பயிர் ஆலோசனையைக் கேளுங்கள்** பகுதியைத் திறக்கவும்.
        """
    ))

# -------------------- KPI OVERVIEW --------------------
st.subheader(tr(
    "Farm production at a glance",
    "பண்ணை உற்பத்தி - ஒரு பார்வையில்"
))
st.caption(tr(
    "These figures describe the records currently selected.",
    "தற்போது தேர்ந்தெடுக்கப்பட்ட பதிவுகளின் விவரங்கள் இவை."
))
m1, m2, m3, m4, m5 = st.columns(5)
m1.metric(tr("Farm records", "பண்ணைப் பதிவுகள்"), f"{len(df):,}")
m2.metric(tr("Districts", "மாவட்டங்கள்"), f"{df.district.nunique():,}")
m3.metric(tr("Crop types", "பயிர் வகைகள்"), f"{df.crop.nunique():,}")
m4.metric(
    tr("Total recorded yield", "மொத்த மகசூல்"),
    f"{df.yield_qtl.sum():,.1f} " + tr("qtl", "குவிண்டால்")
)
m5.metric(
    tr("Average yield", "சராசரி மகசூல்"),
    f"{df.yield_qtl.mean():,.2f} " + tr("qtl", "குவிண்டால்")
)
st.caption(
    tr("Average rainfall: ", "சராசரி மழையளவு: ")
    + f"{df.rainfall_mm.mean():.1f} " + tr("mm", "மிமீ")
    + "  ·  "
    + tr("Average fertilizer: ", "சராசரி உர அளவு: ")
    + f"{df.fertilizer_kg.mean():.1f} " + tr("kg", "கிலோ")
)

# -------------------- TABS --------------------
overview_tab, district_tab, crop_tab, low_tab, advisory_tab, data_tab = st.tabs([
    tr("📊 Production overview", "📊 உற்பத்தி மேலோட்டம்"),
    tr("📍 District analysis", "📍 மாவட்டப் பகுப்பாய்வு"),
    tr("🌾 Crop analysis", "🌾 பயிர் பகுப்பாய்வு"),
    tr("⚠️ Low production finder", "⚠️ குறைந்த உற்பத்தி கண்டறிதல்"),
    tr("🎙️ Ask crop advisory", "🎙️ பயிர் ஆலோசனையைக் கேளுங்கள்"),
    tr("📁 Data & downloads", "📁 தரவு மற்றும் பதிவிறக்கங்கள்"),
])

# -------------------- OVERVIEW --------------------
with overview_tab:
    left, right = st.columns(2)
    with left:
        st.markdown("#### " + tr(
            "Average crop yield by district",
            "மாவட்ட வாரியான சராசரி பயிர் மகசூல்"
        ))
        avg_district = df.groupby("district")["yield_qtl"].mean().sort_values(
            ascending=False
        )
        st.bar_chart(translated_series(avg_district, "district"), height=320)
        st.caption(tr(
            "Average yield per farm record (quintals).",
            "ஒவ்வொரு பண்ணைப் பதிவிற்குமான சராசரி மகசூல் (குவிண்டால்)."
        ))
    with right:
        st.markdown("#### " + tr(
            "Total production by crop",
            "பயிர் வாரியான மொத்த உற்பத்தி"
        ))
        crop_total = df.groupby("crop")["yield_qtl"].sum().sort_values(
            ascending=False
        )
        st.bar_chart(translated_series(crop_total, "crop"), height=320)
        st.caption(tr(
            "Total recorded yield for each crop.",
            "ஒவ்வொரு பயிருக்கும் பதிவான மொத்த மகசூல்."
        ))

    st.markdown("#### " + tr(
        "Rainfall and yield comparison",
        "மழையளவு மற்றும் மகசூல் ஒப்பீடு"
    ))
    scatter_data = df[["rainfall_mm", "yield_qtl", "crop"]].copy()
    if is_tamil():
        scatter_data["பயிர்"] = scatter_data["crop"].map(
            lambda value: translate_value(value, "crop")
        )
        scatter_data = scatter_data.rename(columns={
            "rainfall_mm": "மழையளவு (மிமீ)",
            "yield_qtl": "மகசூல் (குவிண்டால்)",
        }).drop(columns=["crop"])
        st.scatter_chart(
            scatter_data,
            x="மழையளவு (மிமீ)",
            y="மகசூல் (குவிண்டால்)",
            color="பயிர்",
            height=300,
        )
    else:
        st.scatter_chart(
            scatter_data,
            x="rainfall_mm",
            y="yield_qtl",
            color="crop",
            height=300,
        )

    top_district = avg_district.index[0]
    st.info(
        tr(
            "Highest average yield in the selected records: ",
            "தேர்ந்தெடுக்கப்பட்ட பதிவுகளில் அதிக சராசரி மகசூல் உள்ள மாவட்டம்: "
        )
        + f"**{translate_value(top_district, 'district')}** "
        + f"({avg_district.iloc[0]:.2f} "
        + tr("qtl", "குவிண்டால்") + "). "
        + tr(
            "This is a data comparison, not proof of the reason.",
            "இது தரவின் அடிப்படையிலான ஒப்பீடு மட்டுமே; காரணத்தை நிரூபிப்பதில்லை."
        )
    )

# -------------------- DISTRICT ANALYSIS --------------------
with district_tab:
    st.markdown("#### " + tr(
        "District-wise crop production scorecard",
        "மாவட்ட வாரியான பயிர் உற்பத்தி விவரம்"
    ))
    district_summary = df.groupby("district").agg(
        Farm_Records=("farm_id", "count"),
        Crop_Types=("crop", "nunique"),
        Average_Yield_qtl=("yield_qtl", "mean"),
        Total_Yield_qtl=("yield_qtl", "sum"),
        Average_Rainfall_mm=("rainfall_mm", "mean"),
        Average_Fertilizer_kg=("fertilizer_kg", "mean"),
    ).reset_index().sort_values("Average_Yield_qtl", ascending=False)

    district_format = {
        COLUMN_TA.get("Average_Yield_qtl", "Average_Yield_qtl"): "{:.2f}",
        COLUMN_TA.get("Total_Yield_qtl", "Total_Yield_qtl"): "{:.2f}",
        COLUMN_TA.get("Average_Rainfall_mm", "Average_Rainfall_mm"): "{:.1f}",
        COLUMN_TA.get("Average_Fertilizer_kg", "Average_Fertilizer_kg"): "{:.1f}",
    }
    st.dataframe(
        display_frame(district_summary).style.format({
            k: v for k, v in district_format.items()
            if k in display_frame(district_summary).columns
        }),
        use_container_width=True,
        hide_index=True,
    )
    st.markdown("#### " + tr(
        "Compare average yield across districts",
        "மாவட்டங்களின் சராசரி மகசூலை ஒப்பிடுங்கள்"
    ))
    district_chart = district_summary.set_index("district")[
        "Average_Yield_qtl"
    ].copy()
    st.bar_chart(translated_series(district_chart, "district"), height=330)

# -------------------- CROP ANALYSIS --------------------
with crop_tab:
    st.markdown("#### " + tr(
        "Crop-wise yield analysis",
        "பயிர் வாரியான மகசூல் பகுப்பாய்வு"
    ))
    crop_summary = df.groupby("crop").agg(
        Farm_Records=("farm_id", "count"),
        Districts=("district", "nunique"),
        Average_Yield_qtl=("yield_qtl", "mean"),
        Total_Yield_qtl=("yield_qtl", "sum"),
        Average_Rainfall_mm=("rainfall_mm", "mean"),
        Average_Fertilizer_kg=("fertilizer_kg", "mean"),
    ).reset_index().sort_values("Average_Yield_qtl", ascending=False)

    crop_display = display_frame(crop_summary)
    crop_format = {
        COLUMN_TA.get("Average_Yield_qtl", "Average_Yield_qtl"): "{:.2f}",
        COLUMN_TA.get("Total_Yield_qtl", "Total_Yield_qtl"): "{:.2f}",
        COLUMN_TA.get("Average_Rainfall_mm", "Average_Rainfall_mm"): "{:.1f}",
        COLUMN_TA.get("Average_Fertilizer_kg", "Average_Fertilizer_kg"): "{:.1f}",
    }
    st.dataframe(
        crop_display.style.format({
            k: v for k, v in crop_format.items() if k in crop_display.columns
        }),
        use_container_width=True,
        hide_index=True,
    )

    crop_display_options = {
        translate_value(value, "crop"): value
        for value in sorted(df.crop.unique())
    }
    chosen_crop_label = st.selectbox(
        tr("Choose a crop to explore", "ஆய்வு செய்ய ஒரு பயிரைத் தேர்ந்தெடுக்கவும்"),
        list(crop_display_options.keys()),
        key="crop_detail",
    )
    chosen_crop = crop_display_options[chosen_crop_label]
    crop_rows = df[df.crop == chosen_crop]

    ca, cb, cc = st.columns(3)
    ca.metric(
        tr("Selected crop", "தேர்ந்தெடுத்த பயிர்"),
        translate_value(chosen_crop, "crop")
    )
    cb.metric(
        tr("Average yield", "சராசரி மகசூல்"),
        f"{crop_rows.yield_qtl.mean():.2f} " + tr("qtl", "குவிண்டால்")
    )
    cc.metric(
        tr("Total yield", "மொத்த மகசூல்"),
        f"{crop_rows.yield_qtl.sum():.2f} " + tr("qtl", "குவிண்டால்")
    )

    st.markdown("**" + tr(
        "Average yield by district for this crop",
        "இந்தப் பயிரின் மாவட்ட வாரியான சராசரி மகசூல்"
    ) + "**")
    crop_district_chart = crop_rows.groupby("district")[
        "yield_qtl"
    ].mean().sort_values(ascending=False)
    st.bar_chart(
        translated_series(crop_district_chart, "district"),
        height=280
    )
    st.dataframe(
        display_frame(crop_rows),
        use_container_width=True,
        hide_index=True
    )

# -------------------- LOW PRODUCTION FINDER --------------------
with low_tab:
    st.markdown("#### " + tr(
        "Find farms with lower-than-benchmark yield",
        "சராசரியை விடக் குறைவான மகசூல் உள்ள பண்ணைகளைக் கண்டறியுங்கள்"
    ))
    st.write(tr(
        "A record is flagged if its yield is below the chosen percentage of the average for the same crop in the same district.",
        "ஒரே மாவட்டத்தில், ஒரே பயிரின் சராசரி மகசூலில் நீங்கள் தேர்ந்தெடுக்கும் சதவீதத்தை விடக் குறைவாக இருந்தால் அந்தப் பதிவு குறிக்கப்படும்."
    ))
    percent = st.slider(
        tr(
            "Low-yield threshold (% of district + crop average)",
            "குறைந்த மகசூல் வரம்பு (மாவட்டம் + பயிர் சராசரியின் %)"
        ),
        50, 100, 80, 5
    )
    group_average = df.groupby(["district", "crop"])[
        "yield_qtl"
    ].transform("mean")
    threshold = group_average * percent / 100
    low_rows = df[df.yield_qtl < threshold].copy()
    low_rows["District_Crop_Average_qtl"] = group_average.loc[low_rows.index]
    low_rows["Low_Yield_Threshold_qtl"] = threshold.loc[low_rows.index]
    low_rows["Yield_Gap_qtl"] = (
        low_rows["District_Crop_Average_qtl"] - low_rows["yield_qtl"]
    )
    low_rows = low_rows.sort_values("Yield_Gap_qtl", ascending=False)

    la, lb, lc = st.columns(3)
    la.metric(tr("Flagged records", "குறிக்கப்பட்ட பதிவுகள்"), f"{len(low_rows):,}")
    lb.metric(tr("Selected threshold", "தேர்ந்தெடுத்த வரம்பு"), f"{percent}%")
    lc.metric(
        tr("Share of records", "பதிவுகளின் பங்கு"),
        f"{len(low_rows)/len(df)*100:.1f}%"
    )

    if low_rows.empty:
        st.success(tr(
            "No records are below this benchmark.",
            "இந்த வரம்பிற்குக் கீழே பதிவுகள் இல்லை."
        ))
    else:
        st.warning(tr(
            f"{len(low_rows)} farm record(s) may need further review.",
            f"{len(low_rows)} பண்ணைப் பதிவுகள் மேலதிக ஆய்வுக்குத் தேவைப்படலாம்."
        ))
        st.dataframe(
            display_frame(low_rows),
            use_container_width=True,
            hide_index=True
        )

        # Downloads intentionally preserve the original dataset values.
        st.download_button(
            tr(
                "⬇️ Download low-production records (CSV)",
                "⬇️ குறைந்த உற்பத்திப் பதிவுகளைப் பதிவிறக்கவும் (CSV)"
            ),
            low_rows.to_csv(index=False).encode("utf-8-sig"),
            "low_production_farm_records.csv",
            "text/csv",
            use_container_width=True,
        )
        try:
            excel_buffer = BytesIO()
            with pd.ExcelWriter(excel_buffer, engine="openpyxl") as writer:
                low_rows.to_excel(
                    writer, index=False, sheet_name="Low Production"
                )
            st.download_button(
                tr(
                    "⬇️ Download low-production records (Excel)",
                    "⬇️ குறைந்த உற்பத்திப் பதிவுகளைப் பதிவிறக்கவும் (Excel)"
                ),
                excel_buffer.getvalue(),
                "low_production_farm_records.xlsx",
                "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True,
            )
        except Exception:
            st.caption(tr(
                "Excel export requires openpyxl. CSV export is available.",
                "Excel பதிவிறக்கத்திற்கு openpyxl தேவை. CSV பதிவிறக்கம் கிடைக்கும்."
            ))

# -------------------- VOICE + TEXT ADVISORY --------------------
with advisory_tab:
    st.markdown("#### " + tr(
        "Ask a question about your crop or production",
        "உங்கள் பயிர் அல்லது உற்பத்தி குறித்து கேள்வி கேளுங்கள்"
    ))
    st.write(tr(
        "Type your question or record a voice message. Tamil speech is transcribed and translated into English for processing. English speech remains English.",
        "உங்கள் கேள்வியைத் தட்டச்சு செய்யலாம் அல்லது குரல் பதிவு செய்யலாம். தமிழில் பேசினால் அது எழுத்தாக மாற்றப்பட்டு ஆங்கிலத்திற்கும் மொழிபெயர்க்கப்படும். ஆங்கிலத்தில் பேசினால் ஆங்கிலமாகவே இருக்கும்."
    ))

    typed_question = st.text_area(
        tr("Type your question here", "உங்கள் கேள்வியை இங்கே தட்டச்சு செய்யுங்கள்"),
        placeholder=tr(
            "Example: Which district has the lowest average rice yield?",
            "எடுத்துக்காட்டு: எந்த மாவட்டத்தில் நெல் சராசரி மகசூல் குறைவாக உள்ளது?"
        ),
        height=100,
        key="typed_question",
    )

    st.markdown("**" + tr(
        "🎙️ Record your voice message",
        "🎙️ உங்கள் குரல் செய்தியைப் பதிவு செய்யுங்கள்"
    ) + "**")
    st.caption(tr(
        "Use the microphone control below. Allow microphone permission if your browser asks.",
        "கீழே உள்ள மைக்ரோஃபோன் பொத்தானைப் பயன்படுத்துங்கள். உலாவி அனுமதி கேட்டால் மைக்ரோஃபோனை அனுமதிக்கவும்."
    ))

    if "recording_version" not in st.session_state:
        st.session_state.recording_version = 0

    audio_file = st.audio_input(
        tr("Record voice message", "குரல் செய்தியைப் பதிவு செய்யுங்கள்"),
        key=f"farmer_audio_{st.session_state.recording_version}",
    )

    if audio_file is not None:
        st.success(tr(
            "Recording received. Convert it into text or record again.",
            "குரல் பதிவு பெறப்பட்டது. எழுத்தாக மாற்றவும் அல்லது மீண்டும் பதிவு செய்யவும்."
        ))
        voice_col1, voice_col2 = st.columns(2)
        with voice_col1:
            convert_clicked = st.button(
                tr("Convert voice to text", "குரலை எழுத்தாக மாற்றுங்கள்"),
                key="transcribe_voice",
                use_container_width=True,
            )
        with voice_col2:
            delete_clicked = st.button(
                tr("🗑️ Delete and record again", "🗑️ பதிவை நீக்கி மீண்டும் பதிவு செய்யுங்கள்"),
                key="delete_voice",
                use_container_width=True,
            )

        if delete_clicked:
            st.session_state.recording_version += 1
            for key in (
                "voice_original", "voice_english",
                "editable_voice_original", "editable_voice_english",
            ):
                st.session_state.pop(key, None)
            st.rerun()

        if convert_clicked:
            if not API_KEY or client is None:
                st.error(tr(
                    "Groq API key is required for voice recognition. Add GROQ_API_KEY to the .env file beside app.py.",
                    "குரல் அடையாளம் காண Groq API key தேவை. app.py இருக்கும் அதே கோப்புறையில் உள்ள .env கோப்பில் GROQ_API_KEY சேர்க்கவும்."
                ))
            else:
                try:
                    with st.spinner(tr(
                        "Converting your voice message...",
                        "உங்கள் குரல் செய்தி எழுத்தாக மாற்றப்படுகிறது..."
                    )):
                        audio_bytes = audio_file.getvalue()
                        transcription = client.audio.transcriptions.create(
                            file=(
                                audio_file.name or "farmer_voice.wav",
                                audio_bytes,
                                audio_file.type or "audio/wav",
                            ),
                            model=TRANSCRIPTION_MODEL,
                            response_format="verbose_json",
                            temperature=0,
                        )
                        original_text = (
                            getattr(transcription, "text", "") or ""
                        ).strip()
                        detected_language = (
                            getattr(transcription, "language", "") or ""
                        ).lower()

                        st.session_state["voice_original"] = original_text
                        tamil_script = bool(
                            re.search(r"[\u0B80-\u0BFF]", original_text)
                        )

                        if tamil_script or detected_language in ("ta", "tamil"):
                            translation = client.chat.completions.create(
                                model=CHAT_MODEL,
                                messages=[
                                    {
                                        "role": "system",
                                        "content":
                                        "Translate the following Tamil speech into clear English. "
                                        "Preserve the exact meaning and agricultural terms. "
                                        "Return only the English translation."
                                    },
                                    {"role": "user", "content": original_text},
                                ],
                                temperature=0,
                            )
                            st.session_state["voice_english"] = (
                                translation.choices[0].message.content or ""
                            ).strip()
                        else:
                            st.session_state["voice_english"] = original_text

                    st.success(tr(
                        "Voice message converted. Check and edit the text below.",
                        "குரல் எழுத்தாக மாற்றப்பட்டது. கீழே உள்ள உரையைச் சரிபார்த்து திருத்தவும்."
                    ))
                except Exception as error:
                    st.error(
                        tr("Voice conversion failed: ", "குரல் மாற்றம் தோல்வியடைந்தது: ")
                        + str(error)
                    )

    if st.session_state.get("voice_original"):
        st.markdown("**" + tr(
            "Recognised speech (you can correct it)",
            "அடையாளம் காணப்பட்ட பேச்சு (நீங்கள் திருத்தலாம்)"
        ) + "**")
        corrected_original = st.text_area(
            tr("Original recognised text", "அடையாளம் காணப்பட்ட அசல் உரை"),
            value=st.session_state.get("voice_original", ""),
            key="editable_voice_original",
            height=100,
        )
        st.session_state["voice_original"] = corrected_original

        st.markdown("**" + tr(
            "English text for AI processing",
            "AI செயலாக்கத்திற்கான ஆங்கில உரை"
        ) + "**")
        corrected_english = st.text_area(
            tr(
                "Check or edit the English translation",
                "ஆங்கில மொழிபெயர்ப்பைச் சரிபார்த்து திருத்தவும்"
            ),
            value=st.session_state.get("voice_english", ""),
            key="editable_voice_english",
            height=100,
        )
        st.session_state["voice_english"] = corrected_english

    question_to_use = typed_question.strip()
    if not question_to_use and st.session_state.get("voice_english"):
        question_to_use = st.session_state["voice_english"].strip()

    if st.button(
        tr("✨ Get crop yield advice", "✨ பயிர் மகசூல் ஆலோசனையைப் பெறுங்கள்"),
        type="primary",
        key="get_advice",
    ):
        if not API_KEY or client is None:
            st.error(tr(
                "AI advisory needs a Groq API key. Add GROQ_API_KEY to .env beside app.py.",
                "AI ஆலோசனைக்கு Groq API key தேவை. app.py இருக்கும் அதே இடத்தில் உள்ள .env கோப்பில் GROQ_API_KEY சேர்க்கவும்."
            ))
        elif not question_to_use:
            st.warning(tr(
                "Please type a question or record a voice message first.",
                "முதலில் கேள்வியைத் தட்டச்சு செய்யுங்கள் அல்லது குரல் பதிவு செய்யுங்கள்."
            ))
        else:
            summary_frame = (
                df.groupby(["district", "crop"])["yield_qtl"]
                .agg(["mean", "count"])
                .reset_index()
            )
            summary_frame["district"] = summary_frame["district"].map(
                lambda v: translate_value(v, "district")
            )
            summary_frame["crop"] = summary_frame["crop"].map(
                lambda v: translate_value(v, "crop")
            )
            summary = summary_frame.to_string(index=False)

            response_language = "Tamil" if is_tamil() else "English"
            prompt = f"""
You are a farmer-friendly crop yield advisory assistant.
Answer the farmer's question in {response_language}.
Use simple everyday language and short headings. Explain technical terms simply.
Question: {question_to_use}

Use only these selected dataset facts:
Number of records: {len(df)}
Average yield: {df.yield_qtl.mean():.2f} quintals per record
Total recorded yield: {df.yield_qtl.sum():.2f} quintals
Average rainfall: {df.rainfall_mm.mean():.1f} mm
Average fertilizer: {df.fertilizer_kg.mean():.1f} kg
District and crop yield summary:
{summary}

Give a clear answer, identify relevant district/crop records where possible,
and suggest sensible information the farmer should check next. Do not invent
soil, weather, pest or disease facts. Do not prescribe pesticide, chemical
treatment or fertilizer doses. State when the dataset is insufficient.
"""
            try:
                with st.spinner(tr(
                    "Preparing a simple farmer-friendly answer...",
                    "விவசாயிகளுக்குப் புரியும் வகையில் பதில் தயாராகிறது..."
                )):
                    response = client.chat.completions.create(
                        model=CHAT_MODEL,
                        messages=[{"role": "user", "content": prompt}],
                        temperature=0.25,
                    )
                st.markdown("### " + tr(
                    "Your crop yield advice",
                    "உங்கள் பயிர் மகசூல் ஆலோசனை"
                ))
                st.markdown(response.choices[0].message.content or tr(
                    "No answer was returned.",
                    "பதில் கிடைக்கவில்லை."
                ))
            except Exception as error:
                st.error(
                    tr("Could not generate advisory: ", "ஆலோசனையை உருவாக்க முடியவில்லை: ")
                    + str(error)
                )

    with st.expander(tr(
        "Check Groq connection",
        "Groq இணைப்பைச் சரிபார்க்கவும்"
    )):
        if st.button(
            tr("Test API connection", "API இணைப்பைச் சோதிக்கவும்"),
            key="test_groq_connection",
        ):
            if not API_KEY:
                st.error(tr(
                    "API key not found. Check .env beside app.py.",
                    "API key கிடைக்கவில்லை. app.py அருகிலுள்ள .env கோப்பைச் சரிபார்க்கவும்."
                ))
            else:
                try:
                    test = client.chat.completions.create(
                        model=CHAT_MODEL,
                        messages=[{
                            "role": "user",
                            "content": "Reply only: Connected"
                        }],
                        temperature=0,
                    )
                    st.success(test.choices[0].message.content)
                except Exception as error:
                    st.error(
                        tr("Connection failed: ", "இணைப்பு தோல்வியடைந்தது: ")
                        + str(error)
                    )

# -------------------- DATA AND DOWNLOADS --------------------
with data_tab:
    st.markdown("#### " + tr(
        "Selected farm records",
        "தேர்ந்தெடுக்கப்பட்ட பண்ணைப் பதிவுகள்"
    ))
    st.caption(tr(
        f"Showing {len(df):,} of {len(data):,} valid records.",
        f"{len(data):,} சரியான பதிவுகளில் {len(df):,} பதிவுகள் காட்டப்படுகின்றன."
    ))
    st.dataframe(
        display_frame(df),
        use_container_width=True,
        hide_index=True
    )
    st.download_button(
        tr(
            "⬇️ Download selected data (CSV)",
            "⬇️ தேர்ந்தெடுக்கப்பட்ட தரவைப் பதிவிறக்கவும் (CSV)"
        ),
        df.to_csv(index=False).encode("utf-8-sig"),
        "filtered_crop_yield_dataset.csv",
        "text/csv",
    )
    with st.expander(tr(
        "Required dataset columns",
        "தரவுத்தொகுப்பில் தேவையான பத்திகள்"
    )):
        st.code("farm_id,district,crop,season,rainfall_mm,fertilizer_kg,yield_qtl")
        st.write(tr(
            "Required: farm ID, district, crop, season, rainfall (mm), fertilizer (kg), yield (quintals).",
            "தேவையானவை: பண்ணை எண், மாவட்டம், பயிர், பருவம், மழையளவு (மிமீ), உர அளவு (கிலோ), மகசூல் (குவிண்டால்)."
        ))

st.divider()
st.caption(tr(
    "Crop Yield Advisory Assistant · Results are based on the uploaded data. Check local conditions with an agricultural extension officer before making farm decisions.",
    "பயிர் மகசூல் ஆலோசனை உதவியாளர் · முடிவுகள் பதிவேற்றிய தரவை அடிப்படையாகக் கொண்டவை. விவசாய முடிவுகளை எடுப்பதற்கு முன் உள்ளூர் வேளாண்மை அலுவலரிடம் ஆலோசனை பெறுங்கள்."
))
