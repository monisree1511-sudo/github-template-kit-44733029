
# My AI Portfolio
github-template-kit----44733029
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
- AI-assisted Application Development

## My Work

| Day | Folder | What is Inside |
|---|---|---|
| 1 | day1 | Hallucination log and AI tool comparison |
| 2 | 1-prompt-templates | Prompt templates, before-and-after examples and score sheet |
| 3–4 | 2-ai-coding | AI-assisted code, bugs identified and fixes |
| 4 | 3-productivity | Summaries, emails and presentation outlines |
| 5 | 4-mini-project | Crop Yield Advisory Assistant |
| 5 | 5-reflection.md | What AI did well and where it failed |

## Mini Project: Crop Yield Advisory Assistant

### Project Description

Crop Yield Advisory Assistant is a Python-based web application developed using Streamlit, Pandas and Generative AI.

The application analyses agricultural data, including rainfall, fertilizer usage, crop details, districts and yield information. It provides interactive visualizations and AI-powered agricultural insights to help users understand crop yield patterns.






https://github.com/user-attachments/assets/b9b08cc6-02bb-4755-990b-1e001aa6b22a





### Objectives

- Analyse crop yield datasets.
- Identify district-wise crop information.
- Analyse rainfall and fertilizer usage.
- Identify low-yield farms.
- Compare crop yields across different districts and seasons.
- Provide data-driven agricultural insights.
- Generate AI-powered crop advisory responses.

### Technologies Used

- Python
- Streamlit
- Pandas
- Groq API
- Llama 3.3 70B Versatile
- Python-dotenv
- CSV Dataset

### Features

- **Dataset Upload:** Upload agricultural datasets for analysis.
- **Data Validation:** Check required columns and reject invalid datasets.
- **Data Cleaning:** Process and prepare data using Pandas.
- **Agriculture Dashboard:** Display key agricultural statistics.
- **District-wise Analysis:** Analyse crop and yield information by district.
- **Rainfall Analysis:** Filter records using rainfall conditions and thresholds.
- **Fertilizer Analysis:** Explore fertilizer usage and its relationship with crop yield.
- **Crop Yield Analysis:** Compare crop-wise yield information.
- **AI Advisory:** Generate agricultural insights using the Groq API.

### Project Files

| File Name | Description |
|---|---|
| app.py | Main Streamlit application |
| data/ | Contains the agricultural dataset |
| requirements.txt | Required Python libraries |
| README.md | Project documentation |
| .env.example | Example environment variable configuration |

### How to Run the Project

**Step 1: Install the required libraries**

```bash
pip install -r requirements.txt
```

**Step 2: Add your Groq API key**

Create a `.env` file and add:

```env
GROQ_API_KEY=your_groq_api_key
```

**Step 3: Run the application**

```bash
python -m streamlit run app.py
```

**Step 4: Upload the agricultural dataset**

Upload a valid dataset containing the required agricultural information through the application.

### Expected Dataset Columns

- farm_id
- district
- crop
- season
- rainfall_mm
- fertilizer_kg
- yield_qtl

### Future Enhancements

- Support additional dataset formats such as Excel and JSON.
- Improve crop yield prediction using machine learning.
- Add more interactive dashboard features.
- Provide advanced agricultural recommendations.
- Export analysis reports as PDF or Excel.

### Learning Outcomes

Through this project, I learned how to integrate Generative AI with Python applications, analyse agricultural datasets using Pandas, develop interactive dashboards using Streamlit and connect applications with the Groq API.

This project helped me understand the practical applications of Artificial Intelligence and Data Science in agriculture.
