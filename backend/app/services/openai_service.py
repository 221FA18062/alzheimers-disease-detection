"""
OpenAI Explanation Service — Generates natural-language explanations 
for Alzheimer detection predictions using GPT.
"""

import os
from openai import OpenAI


def _get_client():
    """Create and return an OpenAI client."""
    api_key = os.environ.get("OPENAI_API_KEY", "")
    if not api_key:
        raise ValueError("OPENAI_API_KEY environment variable is not set.")
    return OpenAI(api_key=api_key)


def generate_explanation(
    detected: bool,
    confidence: float,
    severity: str | None = None,
    severity_confidence: float | None = None,
) -> str:
    """
    Generate a concise, medically-informative explanation of the MRI analysis.

    Returns a paragraph of natural language explanation suitable for 
    displaying to the user.
    """
    client = _get_client()

    # Build context for the prompt
    if detected:
        detection_text = (
            f"Alzheimer's disease was DETECTED with {confidence}% confidence. "
            f"The severity is classified as {severity} "
            f"(severity confidence: {severity_confidence}%)."
        )
    else:
        detection_text = (
            f"No signs of Alzheimer's disease were detected "
            f"(confidence: {confidence}%)."
        )

    prompt = f"""You are a medical AI assistant explaining brain MRI analysis results to a patient.
The analysis was performed by a machine learning model trained on brain MRI images for Alzheimer's detection.

ANALYSIS RESULTS:
{detection_text}

Your response MUST include these three parts in plain language (no markdown):

1. DETECTION RESULT — Clearly state whether Alzheimer's was detected or not and the confidence level.

2. SEVERITY LEVEL — If detected, state the severity (Mild / Moderate / Severe) and what it means in simple terms. If not detected, you may skip or briefly note that severity does not apply.

3. BASIC CARE / PRECAUTION SUGGESTIONS — Give 2–4 practical next steps: e.g. consult a neurologist, routine check-ups, lifestyle considerations, or when to seek follow-up. Be specific to the result.

GUIDELINES:
- Be empathetic and reassuring but honest. Use plain language.
- Emphasize this is a screening tool, NOT a clinical diagnosis.
- Keep the total response under 200 words.
- Use plain text only — no bullet symbols, no markdown.
"""

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {
                "role": "system",
                "content": "You are a compassionate medical AI assistant that explains brain scan results clearly and accurately.",
            },
            {"role": "user", "content": prompt},
        ],
        temperature=0.7,
        max_tokens=400,
    )

    return response.choices[0].message.content.strip()
