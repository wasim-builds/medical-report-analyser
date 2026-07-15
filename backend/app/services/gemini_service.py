"""
Gemini AI Service — uses Gemini 2.0 Flash for medical report analysis.
Implements:
  - Structured JSON output via response_mime_type="application/json"
  - Exponential backoff retry (3 attempts)
  - Vision mode for images (base64-encoded)
  - Minimal API calls: one call per report
"""
import asyncio
import base64
import json
import time
import logging
from typing import Optional

import google.generativeai as genai
from google.generativeai.types import GenerationConfig

from app.config import GEMINI_API_KEY, MODEL_NAME, MAX_RETRIES
from app.schemas.schemas import GeminiAnalysisOutput

logger = logging.getLogger(__name__)

# Configure Gemini
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)


SYSTEM_PROMPT = """You are a medical report analysis assistant. Your job is to extract structured data from medical reports.

RULES:
1. Output ONLY valid JSON matching the exact schema — no markdown, no extra text.
2. Extract every lab value you can find with its numeric value, unit, and reference range if shown.
3. Provide a 2-3 sentence plain-English summary a patient can understand.
4. Set risk_level: "normal" (all values in range), "monitor" (some values slightly off), "urgent" (critical values).
5. Recommendations should be general informational statements, NOT medical advice.
6. Always include a disclaimer.
7. If a field is not present in the report, use null.

REQUIRED JSON SCHEMA:
{
  "report_type": "string (e.g. CBC, Lipid Panel, Metabolic Panel)",
  "patient_name": "string or null",
  "report_date": "YYYY-MM-DD or null",
  "summary": "string",
  "risk_level": "normal | monitor | urgent",
  "metrics": [
    {
      "name": "string",
      "value": number,
      "unit": "string",
      "reference_min": number or null,
      "reference_max": number or null,
      "status": "normal | low | high | critical",
      "category": "string (CBC | Lipid | Metabolic | Liver | Thyroid | Vitamins | Other)"
    }
  ],
  "recommendations": ["string"],
  "disclaimer": "This analysis is for informational purposes only and does not constitute medical advice. Please consult a qualified healthcare professional for diagnosis and treatment."
}"""


def _build_model() -> genai.GenerativeModel:
    return genai.GenerativeModel(
        model_name=MODEL_NAME,
        generation_config=GenerationConfig(
            response_mime_type="application/json",
            temperature=0.1,  # Low temp for factual extraction
            max_output_tokens=4096,
        ),
        system_instruction=SYSTEM_PROMPT,
    )


async def analyse_report(
    text_content: Optional[str] = None,
    image_bytes: Optional[bytes] = None,
    filename: str = "report",
) -> GeminiAnalysisOutput:
    """
    Call Gemini to analyse a medical report.
    Tries text-based first, falls back to vision if image_bytes provided.
    Retries up to MAX_RETRIES times with exponential backoff.
    """
    model = _build_model()

    # Build content parts
    parts = []
    if text_content and len(text_content.strip()) > 50:
        parts.append(f"Analyse this medical report:\n\n{text_content[:8000]}")
    elif image_bytes:
        parts.append("Analyse this medical report image:")
        parts.append({
            "mime_type": _detect_mime(filename),
            "data": base64.b64encode(image_bytes).decode(),
        })
    else:
        raise ValueError("No content provided for analysis")

    last_error = None
    for attempt in range(MAX_RETRIES):
        try:
            response = await asyncio.to_thread(model.generate_content, parts)
            raw_json = response.text.strip()

            # Strip markdown code fences if model includes them
            if raw_json.startswith("```"):
                raw_json = raw_json.split("```")[1]
                if raw_json.startswith("json"):
                    raw_json = raw_json[4:]

            data = json.loads(raw_json)
            return GeminiAnalysisOutput(**data)

        except json.JSONDecodeError as e:
            logger.warning(f"Attempt {attempt+1}: JSON parse error — {e}")
            last_error = e
        except Exception as e:
            logger.warning(f"Attempt {attempt+1}: Gemini error — {e}")
            last_error = e
            if "quota" in str(e).lower() or "rate" in str(e).lower():
                wait = 2 ** attempt  # 1s, 2s, 4s
                logger.info(f"Rate limited. Waiting {wait}s...")
                await asyncio.sleep(wait)
            else:
                await asyncio.sleep(1)

    raise RuntimeError(f"Gemini analysis failed after {MAX_RETRIES} attempts: {last_error}")


def _detect_mime(filename: str) -> str:
    fname = filename.lower()
    if fname.endswith(".png"):
        return "image/png"
    elif fname.endswith(".pdf"):
        return "application/pdf"
    return "image/jpeg"
