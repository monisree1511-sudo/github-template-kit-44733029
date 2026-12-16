# GitHub Template Kit

**Name:** Mohana Sundari G  
**Course:** T.I.M.E. Generative AI Module  
**Batch / Year:** 2024–2028 Batch | 3rd Year

## About Me

I am Mohana Sundari G, a third-year B.E. CSE student with an interest in Data Science at Sathyabama Institute of Science and Technology.

I am interested in Python, Data Science, Artificial Intelligence and Generative AI. Through this course, I learned to use AI tools, improve my programming skills and develop practical AI-powered applications.

## Skills I Learned

- Python Programming
- Generative AI and Large Language Models (LLMs)
- Prompt Engineering
- Streamlit Application Development
- Data Analysis using Pandas
- Data Visualization
- Groq API Integration
- Speech-to-Text Integration
- Multilingual Application Development
- AI-assisted Application Development

## My Work

| **Day** | **Folder** | **What is Inside** |
|---|---|---|
| 1 | `day1` | Hallucination log and AI tool comparison |
| 2 | `1-prompt-templates` | Prompt templates, before-and-after examples and score sheet |
| 3–4 | `2-ai-coding` | AI-assisted code, bugs identified and fixes |
| 4 | `3-productivity` | Summaries, emails and presentation outlines |
| 5 | `4-mini-project` | Crop Yield Advisory Assistant |
| 5 | `5-reflection.md` | What AI did well and where it failed |

## Mini Project: Crop Yield Advisory Assistant

### Project Description

Crop Yield Advisory Assistant is a Python-based web application developed using Streamlit, Pandas and Generative AI.

The application analyses agricultural data, including rainfall, fertilizer usage, crop details, districts, seasons and yield information. It provides interactive visualizations, data filtering and AI-powered agricultural insights to help users understand crop yield patterns.

The application also supports English and Tamil interfaces, along with voice-based input for asking agricultural questions.

### Project Demonstration






https://github.com/user-attachments/assets/726a941b-e964-4ccc-b1d1-079768bd8714






### Objectives

- Analyse agricultural crop-yield datasets.
- Identify district-wise crop information.
- Analyse rainfall and fertilizer usage.
- Identify low-production farms.
- Compare crop yields across districts and seasons.
- Provide data-driven agricultural insights.
- Generate AI-powered crop advisory responses.
- Support users through English and Tamil interfaces.
- Enable voice-based interaction for agricultural queries.

### Technologies Used

- Python
- Streamlit
- Pandas
- Groq API
- Groq-supported LLM
- Groq Whisper Speech-to-Text
- Python-dotenv
- CSV and Excel datasets

### Features

- **Dataset Upload:** Upload agricultural datasets in CSV, Excel and JSON formats.
- **Data Validation:** Validate required columns and identify invalid datasets.
- **Data Cleaning:** Process and prepare agricultural records using Pandas.
- **Bilingual Interface:** Switch between English and Tamil throughout the supported application interface.
- **Agriculture Dashboard:** Display important agricultural statistics and key performance indicators.
- **District-wise Analysis:** Analyse crop and yield information by district.
- **Crop Analysis:** Compare crop-wise yield and production information.
- **Rainfall Analysis:** Explore agricultural records using rainfall conditions and thresholds.
- **Fertilizer Analysis:** Examine fertilizer usage and its relationship with crop yield.
- **Low-Production Finder:** Identify farms with lower yields based on a selected threshold.
- **AI Advisory:** Generate agricultural insights using the Groq API and the selected dataset.
- **Voice Input:** Ask agricultural questions using voice recording.
- **Speech-to-Text:** Convert recorded speech into text using Groq Whisper.
- **Tamil Voice Support:** Process Tamil voice questions through transcription and translation.
- **Editable Voice Transcript:** Review and edit the recognized text before generating an advisory.
- **Recording Controls:** Delete a recording and record again when needed.
- **Data Downloads:** Download filtered agricultural records and low-production results as CSV or Excel files.

### Project Files

| **File Name** | **Description** |
|---|---|
| `app.py` | Main Streamlit application |
| `data/` | Contains the agricultural dataset |
| `requirements.txt` | Required Python libraries |
| `README.md` | Project documentation |
| `.env.example` | Example environment variable configuration |

### How to Run the Project

**Step 1: Install the required libraries**

```bash
pip install -r requirements.txt
```

**Step 2: Add your Groq API key**

Create a `.env` file in the project folder and add:

```env
GROQ_API_KEY=your_groq_api_key
```

Keep your actual `.env` file private. Do not upload it to GitHub.

**Step 3: Run the application**

```bash
python -m streamlit run app.py
```

**Step 4: Upload the agricultural dataset**

Open the application in your browser and upload a valid dataset containing the required agricultural columns.

### Expected Dataset Columns

- `farm_id`
- `district`
- `crop`
- `season`
- `rainfall_mm`
- `fertilizer_kg`
- `yield_qtl`

### Future Enhancements

- Improve crop yield prediction using machine learning.
- Integrate real-time weather information.
- Add more interactive dashboard features.
- Provide advanced agricultural recommendations.
- Generate downloadable PDF analysis reports.
- Improve voice recognition and multilingual support.

### Learning Outcomes

Through this project, I learned how to integrate Generative AI with Python applications, analyse agricultural datasets using Pandas, develop interactive dashboards using Streamlit and connect applications with the Groq API.

I also gained practical experience in speech-to-text integration, multilingual application development, dataset validation, debugging and building user-friendly AI-powered applications.

This project helped me understand the practical applications of Artificial Intelligence and Data Science in agriculture.
