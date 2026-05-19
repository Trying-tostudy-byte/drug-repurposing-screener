# Drug Repurposing Screener

An AI-powered tool that screens existing approved drugs for potential repurposing 
against a target disease, using evidence from PubMed and ClinicalTrials.gov.

## What it does
- Fetches relevant abstracts from PubMed using the E-utilities API
- Pulls clinical trial data from ClinicalTrials.gov
- Uses an LLM (Groq/LLaMA) to score each drug's repurposing potential (1–5)
- Displays ranked results with mechanistic rationale and evidence quality

## Tech stack
Python · Streamlit · Groq API · PubMed E-utilities · ClinicalTrials.gov API

## How to run
1. Clone the repo
2. Create a virtual environment and install dependencies
   pip install -r requirements.txt
3. Set your Groq API key
   set GROQ_API_KEY=your-key-here
4. Run the app
   streamlit run app.py
