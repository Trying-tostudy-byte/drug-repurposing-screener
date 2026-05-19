import streamlit as st
from screener import fetch_pubmed_abstracts, fetch_trials, score_repurposing
import pandas as pd

st.set_page_config(
    page_title="Drug Repurposing Screener",
    page_icon="🧬",
    layout="wide"
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Serif+Display&family=DM+Sans:wght@300;400;500&display=swap');

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}

.main { background-color: #0f1117; }

.hero {
    background: linear-gradient(135deg, #0f1117 0%, #1a1f2e 50%, #0f1117 100%);
    border: 1px solid #2a2f3e;
    border-radius: 16px;
    padding: 48px 40px 36px;
    margin-bottom: 32px;
    position: relative;
    overflow: hidden;
}

.hero::before {
    content: '';
    position: absolute;
    top: -60px; right: -60px;
    width: 220px; height: 220px;
    background: radial-gradient(circle, rgba(99,179,237,0.08) 0%, transparent 70%);
    border-radius: 50%;
}

.hero-tag {
    display: inline-block;
    background: rgba(99,179,237,0.12);
    color: #63b3ed;
    font-size: 11px;
    font-weight: 500;
    letter-spacing: 1.5px;
    text-transform: uppercase;
    padding: 4px 12px;
    border-radius: 20px;
    border: 1px solid rgba(99,179,237,0.2);
    margin-bottom: 16px;
}

.hero h1 {
    font-family: 'DM Serif Display', serif !important;
    font-size: 38px !important;
    font-weight: 400 !important;
    color: #f0f4ff !important;
    line-height: 1.2 !important;
    margin: 0 0 12px !important;
}

.hero p {
    color: #8892a4;
    font-size: 15px;
    line-height: 1.7;
    margin: 0;
    max-width: 520px;
}

.section-label {
    font-size: 11px;
    font-weight: 500;
    letter-spacing: 1.5px;
    text-transform: uppercase;
    color: #63b3ed;
    margin-bottom: 8px;
}

.result-card {
    background: #1a1f2e;
    border: 1px solid #2a2f3e;
    border-radius: 12px;
    padding: 20px 24px;
    margin-bottom: 12px;
    transition: border-color 0.2s;
}

.result-card:hover { border-color: #4a5568; }

.drug-name {
    font-family: 'DM Serif Display', serif;
    font-size: 20px;
    color: #f0f4ff;
    margin-bottom: 4px;
}

.score-badge {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 3px 10px;
    border-radius: 20px;
    font-size: 12px;
    font-weight: 500;
}

.score-high { background: rgba(72,187,120,0.15); color: #68d391; border: 1px solid rgba(72,187,120,0.25); }
.score-mid  { background: rgba(236,201,75,0.15);  color: #f6e05e; border: 1px solid rgba(236,201,75,0.25); }
.score-low  { background: rgba(252,129,74,0.15);  color: #fc8181; border: 1px solid rgba(252,129,74,0.25); }

.evidence-tag {
    display: inline-block;
    font-size: 11px;
    padding: 2px 8px;
    border-radius: 4px;
    font-weight: 500;
    text-transform: uppercase;
    letter-spacing: 0.5px;
}
.ev-strong { background: rgba(72,187,120,0.1);  color: #68d391; }
.ev-moderate{ background: rgba(236,201,75,0.1); color: #f6e05e; }
.ev-weak   { background: rgba(252,129,74,0.1);  color: #fc8181; }
.ev-unknown{ background: rgba(160,174,192,0.1); color: #a0aec0; }

.rationale-text {
    color: #a0aec0;
    font-size: 14px;
    line-height: 1.7;
    margin: 12px 0 0;
    padding-top: 12px;
    border-top: 1px solid #2a2f3e;
}

.caveat-text {
    color: #718096;
    font-size: 13px;
    font-style: italic;
    margin-top: 8px;
}

.step-indicator {
    display: flex;
    align-items: center;
    gap: 10px;
    color: #a0aec0;
    font-size: 13px;
    margin: 6px 0;
}

.step-dot {
    width: 8px; height: 8px;
    border-radius: 50%;
    background: #63b3ed;
    animation: pulse 1.2s infinite;
    flex-shrink: 0;
}

@keyframes pulse {
    0%, 100% { opacity: 1; transform: scale(1); }
    50% { opacity: 0.4; transform: scale(0.8); }
}

.stButton > button {
    background: #63b3ed !important;
    color: #0f1117 !important;
    font-weight: 500 !important;
    border: none !important;
    border-radius: 8px !important;
    padding: 10px 28px !important;
    font-size: 14px !important;
    transition: all 0.2s !important;
}
.stButton > button:hover {
    background: #90cdf4 !important;
    transform: translateY(-1px) !important;
}

.stTextInput input, .stTextArea textarea {
    background: #1a1f2e !important;
    border: 1px solid #2a2f3e !important;
    border-radius: 8px !important;
    color: #f0f4ff !important;
    font-family: 'DM Sans', sans-serif !important;
}
.stTextInput input:focus, .stTextArea textarea:focus {
    border-color: #63b3ed !important;
    box-shadow: 0 0 0 2px rgba(99,179,237,0.15) !important;
}

div[data-testid="stDownloadButton"] button {
    background: transparent !important;
    border: 1px solid #2a2f3e !important;
    color: #a0aec0 !important;
    font-size: 13px !important;
}
div[data-testid="stDownloadButton"] button:hover {
    border-color: #63b3ed !important;
    color: #63b3ed !important;
}

.summary-table {
    width: 100%;
    border-collapse: collapse;
    margin-top: 8px;
}
.summary-table th {
    text-align: left;
    font-size: 11px;
    font-weight: 500;
    letter-spacing: 1px;
    text-transform: uppercase;
    color: #4a5568;
    padding: 8px 12px;
    border-bottom: 1px solid #2a2f3e;
}
.summary-table td {
    padding: 12px;
    font-size: 14px;
    color: #a0aec0;
    border-bottom: 1px solid #1a1f2e;
    vertical-align: middle;
}
.summary-table tr:last-child td { border-bottom: none; }
</style>
""", unsafe_allow_html=True)


# ── Hero ──────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero">
  <div class="hero-tag">🧬 AI-Powered</div>
  <h1>Drug Repurposing Screener</h1>
  <p>Enter a disease and a list of candidate drugs. The tool pulls evidence from PubMed and ClinicalTrials.gov, then uses AI to score each drug's repurposing potential.</p>
</div>
""", unsafe_allow_html=True)


# ── Inputs ────────────────────────────────────────────────────────────────────
col1, col2 = st.columns([1, 1], gap="large")

with col1:
    st.markdown('<div class="section-label">Target Disease</div>', unsafe_allow_html=True)
    disease = st.text_input(
        label="disease",
        placeholder="e.g. Alzheimer's disease",
        label_visibility="collapsed"
    )

with col2:
    st.markdown('<div class="section-label">Candidate Drugs — one per line</div>', unsafe_allow_html=True)
    drugs_input = st.text_area(
        label="drugs",
        placeholder="Metformin\nRapamycin\nLosartan",
        height=110,
        label_visibility="collapsed"
    )

st.markdown("<br>", unsafe_allow_html=True)
run = st.button("Screen candidates →")


# ── Run ───────────────────────────────────────────────────────────────────────
if run:
    if not disease or not drugs_input.strip():
        st.warning("Please enter a disease and at least one drug.")
    else:
        drugs = [d.strip() for d in drugs_input.strip().split("\n") if d.strip()]
        results = []

        st.markdown("<br>", unsafe_allow_html=True)
        status_box = st.empty()

        for i, drug in enumerate(drugs):
            status_box.markdown(f"""
            <div class="result-card">
                <div class="section-label">Screening {i+1} of {len(drugs)}</div>
                <div class="step-indicator"><div class="step-dot"></div> Fetching PubMed abstracts for <strong style="color:#f0f4ff">{drug}</strong>...</div>
                <div class="step-indicator" style="opacity:0.4"><div class="step-dot" style="background:#4a5568;animation:none"></div> Checking ClinicalTrials.gov</div>
                <div class="step-indicator" style="opacity:0.4"><div class="step-dot" style="background:#4a5568;animation:none"></div> Scoring with AI</div>
            </div>
            """, unsafe_allow_html=True)
            abstracts = fetch_pubmed_abstracts(drug, disease)

            status_box.markdown(f"""
            <div class="result-card">
                <div class="section-label">Screening {i+1} of {len(drugs)}</div>
                <div class="step-indicator" style="opacity:0.5"><div class="step-dot" style="background:#68d391;animation:none"></div> PubMed abstracts fetched</div>
                <div class="step-indicator"><div class="step-dot"></div> Checking ClinicalTrials.gov for <strong style="color:#f0f4ff">{drug}</strong>...</div>
                <div class="step-indicator" style="opacity:0.4"><div class="step-dot" style="background:#4a5568;animation:none"></div> Scoring with AI</div>
            </div>
            """, unsafe_allow_html=True)
            trials = fetch_trials(drug, disease)

            status_box.markdown(f"""
            <div class="result-card">
                <div class="section-label">Screening {i+1} of {len(drugs)}</div>
                <div class="step-indicator" style="opacity:0.5"><div class="step-dot" style="background:#68d391;animation:none"></div> PubMed abstracts fetched</div>
                <div class="step-indicator" style="opacity:0.5"><div class="step-dot" style="background:#68d391;animation:none"></div> Clinical trials fetched</div>
                <div class="step-indicator"><div class="step-dot"></div> Scoring with AI...</div>
            </div>
            """, unsafe_allow_html=True)
            result = score_repurposing(drug, disease, abstracts, trials)
            results.append(result)

        status_box.empty()

        df = pd.DataFrame(results).sort_values("repurposing_score", ascending=False)

        # ── Results header ────────────────────────────────────────────────────
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown('<div class="section-label">Results</div>', unsafe_allow_html=True)
        st.markdown(f"<p style='color:#8892a4;font-size:14px;margin-bottom:20px'>Screened <strong style='color:#f0f4ff'>{len(drugs)}</strong> drug(s) against <strong style='color:#f0f4ff'>{disease}</strong> — ranked by repurposing score</p>", unsafe_allow_html=True)

        # ── Score bar ─────────────────────────────────────────────────────────
        score_cols = st.columns(len(drugs))
        for idx, (_, row) in enumerate(df.iterrows()):
            score = row["repurposing_score"]
            cls = "score-high" if score >= 4 else "score-mid" if score == 3 else "score-low"
            bar_color = "#68d391" if score >= 4 else "#f6e05e" if score == 3 else "#fc8181"
            with score_cols[idx]:
                st.markdown(f"""
                <div style="background:#1a1f2e;border:1px solid #2a2f3e;border-radius:12px;padding:16px;text-align:center">
                    <div style="font-family:'DM Serif Display',serif;font-size:18px;color:#f0f4ff;margin-bottom:8px">{row['drug']}</div>
                    <div style="font-size:32px;font-weight:300;color:{bar_color};line-height:1">{score}<span style="font-size:16px;color:#4a5568">/5</span></div>
                    <div style="margin-top:8px;height:4px;background:#2a2f3e;border-radius:2px">
                        <div style="height:4px;width:{score*20}%;background:{bar_color};border-radius:2px;transition:width 0.5s"></div>
                    </div>
                </div>
                """, unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        # ── Detailed cards ────────────────────────────────────────────────────
        st.markdown('<div class="section-label">Detailed Breakdown</div>', unsafe_allow_html=True)
        st.markdown("<br>", unsafe_allow_html=True)

        for _, row in df.iterrows():
            score = row["repurposing_score"]
            score_cls = "score-high" if score >= 4 else "score-mid" if score == 3 else "score-low"
            ev = str(row["evidence_quality"]).lower()
            ev_cls = f"ev-{ev}" if ev in ["strong","moderate","weak"] else "ev-unknown"

            st.markdown(f"""
            <div class="result-card">
                <div style="display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:8px">
                    <div class="drug-name">{row['drug']}</div>
                    <div style="display:flex;gap:8px;align-items:center">
                        <span class="evidence-tag {ev_cls}">{ev}</span>
                        <span class="score-badge {score_cls}">Score {score}/5</span>
                    </div>
                </div>
                <div class="rationale-text">{row['mechanistic_rationale']}</div>
                <div class="caveat-text">⚠ {row['caveats']}</div>
            </div>
            """, unsafe_allow_html=True)

        # ── Download ──────────────────────────────────────────────────────────
        st.markdown("<br>", unsafe_allow_html=True)
        csv = df.to_csv(index=False)
        st.download_button(
            "⬇ Download results as CSV",
            csv,
            "repurposing_results.csv",
            "text/csv"
        )