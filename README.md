
# Crop Yield Advisory Assistant 🌾

## 1. Project Overview
The Crop Yield Advisory Assistant is a data-based application that helps agriculture officers compare crop yields across farms and identify farms with lower yields.

It uses Python, Pandas, Streamlit and Groq AI to generate simple crop advisories in English and Tamil.




https://github.com/user-attachments/assets/3e4e14af-00ac-4d78-bc81-08790d04e716





## 2. Objectives
- Analyse farm-level crop yield data.
- Calculate average yield by district and crop.
- Identify farms below 80% of their district average yield.
- Generate AI-based crop advisories.
- Translate advisories into Tamil.
- Generate questions that agriculture officers can ask farmers.

## 3. Technologies Used
- Python
- Streamlit
- Pandas
- Groq API
- LLM: openai/gpt-oss-120b

## 4. Dataset
The project uses a synthetic sample dataset containing 120 farm records.

Columns:
- farm_id
- district
- crop
- season
- rainfall_mm
- fertilizer_kg
- yield_qtl

## 5. Main Features
- CSV file upload and validation.
- Agriculture dashboard.
- District-wise yield comparison.
- Crop-wise yield analysis.
- Low-yield farm identification.
- Rainfall and fertilizer visualisations.
- English and Tamil AI advisory generation.
- Farmer question generation.

## 6. AI Workflow
1. Pandas processes the uploaded farm data.
2. Low-yield farms are identified using district averages.
3. Selected farm details and calculated statistics are sent to Groq AI.
4. Groq generates an English advisory, Tamil translation and farmer questions.

## 7. Responsible AI
- AI uses only the selected farm information and relevant calculated statistics.
- It does not assume definite causes of low yield.
- It does not recommend specific pesticides or chemical doses.
- Local agricultural experts should verify any suggested action.
- Synthetic sample data is used for demonstration.

## 8. Installation

Install dependencies:

pip install -r requirements.txt

Run the application:

streamlit run app.py

Set GROQ_API_KEY in your local .env file before using AI features.

## 9. Testing
Testing details are available in test-log.md.

## 10. Future Improvements
- Support additional regional languages.
- Add more crop and district datasets.
- Improve advisory presentation.
- Deploy the application online.
