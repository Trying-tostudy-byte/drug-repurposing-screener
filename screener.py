import requests
import os
import json
from groq import Groq

client = Groq(api_key=os.environ["GROQ_API_KEY"])

def fetch_pubmed_abstracts(drug, disease, max_results=5):
    query = f"{drug}[Title/Abstract] AND {disease}[Title/Abstract]"
    search_url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
    params = {"db": "pubmed", "term": query, "retmax": max_results, "retmode": "json"}
    try:
        ids = requests.get(search_url, params=params).json()["esearchresult"]["idlist"]
        if not ids:
            return "No abstracts found."
        fetch_url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"
        abstracts = requests.get(fetch_url, params={
            "db": "pubmed", "id": ",".join(ids),
            "rettype": "abstract", "retmode": "text"
        })
        return abstracts.text
    except Exception as e:
        return f"PubMed fetch failed: {e}"

def fetch_trials(drug, disease):
    try:
        url = "https://clinicaltrials.gov/api/v2/studies"
        params = {
            "query.term": f"{drug} {disease}",
            "pageSize": 5,
            "fields": "BriefTitle,Phase,OverallStatus"
        }
        data = requests.get(url, params=params).json()
        studies = data.get("studies", [])
        if not studies:
            return "No trials found."
        lines = []
        for s in studies:
            title = s["protocolSection"]["identificationModule"].get("briefTitle", "N/A")
            phase = s["protocolSection"].get("designModule", {}).get("phases", ["N/A"])
            status = s["protocolSection"]["statusModule"].get("overallStatus", "N/A")
            lines.append(f"- {title} | Phase: {phase} | Status: {status}")
        return "\n".join(lines)
    except Exception as e:
        return f"Trials fetch failed: {e}"

def score_repurposing(drug, disease, abstracts, trials):
    prompt = f"""You are a biomedical research assistant.
Drug: {drug}
Disease: {disease}

PubMed evidence:
{abstracts[:2000]}

Clinical trials:
{trials}

Evaluate the repurposing potential. Respond ONLY in valid JSON with these exact keys:
drug, disease, mechanistic_rationale, evidence_quality (strong/moderate/weak), repurposing_score (integer 1-5), caveats.
No markdown, no backticks, just raw JSON."""

    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3
        )
        text = response.choices[0].message.content.strip()
        if text.startswith("```"):
            text = text.split("```")[1]
            if text.startswith("json"):
                text = text[4:]
        return json.loads(text.strip())
    except Exception as e:
        return {
            "drug": drug,
            "disease": disease,
            "mechanistic_rationale": "Error during scoring.",
            "evidence_quality": "unknown",
            "repurposing_score": 0,
            "caveats": str(e)
        }