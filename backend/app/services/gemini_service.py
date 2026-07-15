"""
Ollama AI Service — uses a LOCAL model for medical report analysis.
✅ Zero API limits — runs 100% on your machine
✅ No internet required after model download
✅ Supports: llama3.2:3b (fast), llama3.1:8b (better quality), mistral:7b, phi3:mini
✅ Structured JSON output via Ollama's native format option
✅ Exponential backoff retry (3 attempts)
✅ One call per report — efficient
"""
import asyncio
import json
import logging
from typing import Optional

import httpx

from app.config import OLLAMA_HOST, OLLAMA_MODEL, MAX_RETRIES
from app.schemas.schemas import GeminiAnalysisOutput  # reusing same schema

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are a medical report analysis assistant. Extract structured data from medical reports.

CRITICAL RULES:
1. Output ONLY valid JSON — no markdown, no code fences, no extra text whatsoever.
2. Extract EVERY lab value with its numeric value, unit, and reference range if shown.
3. If the document is a DOCTOR'S PRESCRIPTION, extract the prescribed medicines into the "medicines" array (name, dosage, frequency, duration).
4. Write a 2-3 sentence plain-English summary a patient can understand. Translate the summary and recommendations into the requested language (default is English).
5. Set risk_level: "normal" (all values ok), "monitor" (some off), "urgent" (critical values).
6. Recommendations = general informational statements only, NOT medical advice.
7. If a field is missing from the report, use null.

OUTPUT THIS EXACT JSON STRUCTURE (no deviation):
{
  "report_type": "string",
  "patient_name": null,
  "report_date": null,
  "summary": "string",
  "risk_level": "normal",
  "metrics": [
    {
      "name": "string",
      "value": 0.0,
      "unit": "string",
      "reference_min": null,
      "reference_max": null,
      "status": "normal",
      "category": "string"
    }
  ],
  "medicines": [
    {
      "name": "string",
      "dosage": "string",
      "frequency": "string",
      "duration": "string"
    }
  ],
  "recommendations": ["string"],
  "disclaimer": "This analysis is for informational purposes only and does not constitute medical advice. Please consult a qualified healthcare professional."
}"""

USER_PROMPT_TEMPLATE = """Analyse this medical report and return ONLY valid JSON.
Please translate the 'summary' and 'recommendations' into {language}.

{content}

Remember: output ONLY the JSON object, nothing else."""


async def analyse_report(
    text_content: Optional[str] = None,
    image_bytes: Optional[bytes] = None,
    filename: str = "report",
    language: str = "English",
) -> GeminiAnalysisOutput:
    """
    Call local Ollama model to analyse a medical report.
    - text_content: extracted text from PDF/TXT
    - image_bytes: raw image bytes (for future vision support)
    Retries up to MAX_RETRIES times with exponential backoff.
    """
    if not text_content and not image_bytes:
        raise ValueError("No content provided for analysis")

    content = text_content[:6000] if text_content else "(Image report — text not available)"
    prompt = USER_PROMPT_TEMPLATE.format(content=content, language=language)

    last_error = None
    for attempt in range(MAX_RETRIES):
        try:
            result = await _call_ollama(prompt)
            parsed = _parse_response(result)
            return GeminiAnalysisOutput(**parsed)

        except json.JSONDecodeError as e:
            logger.warning(f"Attempt {attempt+1}: JSON parse error — {e}")
            last_error = e
            await asyncio.sleep(1)

        except httpx.ConnectError:
            raise RuntimeError(
                "Cannot connect to Ollama. Is it running? Start it with: ollama serve"
            )

        except Exception as e:
            logger.warning(f"Attempt {attempt+1}: Error — {e}")
            last_error = e
            await asyncio.sleep(2 ** attempt)

    raise RuntimeError(f"Analysis failed after {MAX_RETRIES} attempts: {last_error}")


async def _call_ollama(prompt: str) -> str:
    """Make async HTTP call to local Ollama API."""
    async with httpx.AsyncClient(timeout=120.0) as client:
        response = await client.post(
            f"{OLLAMA_HOST}/api/generate",
            json={
                "model": OLLAMA_MODEL,
                "prompt": prompt,
                "system": SYSTEM_PROMPT,
                "stream": False,
                "format": "json",          # Native JSON mode — forces valid JSON output
                "options": {
                    "temperature": 0.1,    # Low temp for factual extraction
                    "num_predict": 2048,   # Max output tokens
                    "top_p": 0.9,
                },
            },
        )
        response.raise_for_status()
        data = response.json()
        return data.get("response", "")


def _parse_response(raw: str) -> dict:
    """Parse and validate the model's JSON response."""
    raw = raw.strip()

    # Strip markdown code fences if model ignores format:json
    if raw.startswith("```"):
        lines = raw.split("\n")
        raw = "\n".join(
            line for line in lines
            if not line.strip().startswith("```")
        )

    data = json.loads(raw)

    # Ensure required top-level fields exist with fallbacks
    return {
        "report_type": data.get("report_type", "Medical Report"),
        "patient_name": data.get("patient_name"),
        "report_date": data.get("report_date"),
        "summary": data.get("summary", "Report analysed successfully."),
        "risk_level": data.get("risk_level", "normal"),
        "metrics": data.get("metrics", []),
        "medicines": data.get("medicines", []),
        "recommendations": data.get("recommendations", []),
        "disclaimer": data.get(
            "disclaimer",
            "This analysis is for informational purposes only. Consult a healthcare professional."
        ),
    }


async def check_ollama_health() -> dict:
    """Check if Ollama is running and the model is available."""
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            # Check if Ollama is running
            r = await client.get(f"{OLLAMA_HOST}/api/tags")
            r.raise_for_status()
            models = r.json().get("models", [])
            available = [m["name"] for m in models]
            model_ready = any(OLLAMA_MODEL.split(":")[0] in m for m in available)
            return {
                "ollama_running": True,
                "model": OLLAMA_MODEL,
                "model_ready": model_ready,
                "available_models": available,
            }
    except httpx.ConnectError:
        return {"ollama_running": False, "model": OLLAMA_MODEL, "model_ready": False}
    except Exception as e:
        return {"ollama_running": False, "error": str(e)}
