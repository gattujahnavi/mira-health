# ai_service.py
"""
AI Health Prediction Service using Google Gemini API.
Analyses patient blood test values and generates a health risk assessment.
"""
import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

# Configure Gemini
_api_key = os.getenv("GEMINI_API_KEY", "")
if _api_key:
    genai.configure(api_key=_api_key)


# ── Reference ranges for context in the prompt ────────────────────────────────
REFERENCE_RANGES = """
Normal reference ranges:
- Glucose (fasting): 70–99 mg/dL | Pre-diabetic: 100–125 | Diabetic: ≥126
- Haemoglobin: Men 13.5–17.5 g/dL | Women 12.0–15.5 g/dL
- Cholesterol (total): Desirable <200 mg/dL | Borderline 200–239 | High ≥240
"""


def generate_health_prediction(
    full_name: str,
    age: int,
    glucose: float,
    haemoglobin: float,
    cholesterol: float,
) -> str:
    """
    Call Gemini API with patient blood test values.
    Returns a concise health risk assessment paragraph.

    Falls back to a rule-based assessment if API key is not set.
    """
    if not _api_key:
        # Fallback: rule-based assessment when no API key is configured
        return _rule_based_assessment(glucose, haemoglobin, cholesterol)

    prompt = f"""
You are a clinical health screening assistant. Analyse the following blood test results
for a patient and provide a concise health risk assessment.

PATIENT: {full_name}, Age: {age} years

BLOOD TEST RESULTS:
- Glucose (fasting): {glucose} mg/dL
- Haemoglobin: {haemoglobin} g/dL
- Total Cholesterol: {cholesterol} mg/dL

{REFERENCE_RANGES}

INSTRUCTIONS:
1. Compare each value to the reference ranges above.
2. Identify any values outside normal limits.
3. Mention possible health conditions suggested by the values (e.g., diabetes risk, anaemia, hypercholesterolaemia).
4. Give an overall risk level: Low / Moderate / High.
5. Recommend 2–3 practical lifestyle or follow-up actions.
6. Keep the response under 120 words, professional, and easy for a patient to understand.
7. Start with "Risk Level: [Low/Moderate/High]" on its own line.
8. Do NOT use markdown formatting — plain text only.
"""

    try:
        model = genai.GenerativeModel("gemini-1.5-flash")
        response = model.generate_content(prompt)
        return response.text.strip()
    except Exception as e:
        # Graceful fallback on API error
        return f"AI assessment unavailable ({str(e)[:60]}). " + _rule_based_assessment(
            glucose, haemoglobin, cholesterol
        )


def _rule_based_assessment(glucose: float, haemoglobin: float, cholesterol: float) -> str:
    """
    Simple rule-based fallback when Gemini API is unavailable.
    Uses standard clinical reference ranges.
    """
    issues = []
    risk = "Low"

    # Glucose analysis
    if glucose >= 126:
        issues.append("glucose level suggests possible diabetes")
        risk = "High"
    elif glucose >= 100:
        issues.append("glucose is in pre-diabetic range")
        risk = "Moderate"

    # Haemoglobin analysis (using average threshold)
    if haemoglobin < 12.0:
        issues.append("haemoglobin is low, possible anaemia")
        risk = "High" if risk != "High" else risk
    elif haemoglobin < 13.5:
        issues.append("haemoglobin slightly below optimal range")
        if risk == "Low":
            risk = "Moderate"

    # Cholesterol analysis
    if cholesterol >= 240:
        issues.append("high cholesterol increases cardiovascular risk")
        risk = "High" if risk != "High" else risk
    elif cholesterol >= 200:
        issues.append("borderline high cholesterol")
        if risk == "Low":
            risk = "Moderate"

    if not issues:
        return (
            "Risk Level: Low\n"
            "All blood test values are within normal reference ranges. "
            "Continue maintaining a healthy lifestyle with regular exercise and a balanced diet. "
            "Schedule routine check-ups annually."
        )

    return (
        f"Risk Level: {risk}\n"
        f"Findings: {'; '.join(issues).capitalize()}. "
        "Recommend consulting a healthcare professional for further evaluation, "
        "maintaining a balanced diet, and regular physical activity."
    )
