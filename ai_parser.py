import json
import os
import re
from typing import Dict, Optional

from huggingface_hub import InferenceClient
from dotenv import load_dotenv

from utils.currencies import CURRENCY_ALIASES, CURRENCY_OPTIONS

load_dotenv()

HF_TOKEN = os.getenv("HF_TOKEN", "").strip()
HF_MODEL = os.getenv("HF_MODEL", "meta-llama/Meta-Llama-3-8B-Instruct").strip()


def _normalize_currency(value: Optional[str]) -> Optional[str]:
    if not value:
        return None

    cleaned = value.strip().lower()

    if cleaned.upper() in CURRENCY_OPTIONS:
        return cleaned.upper()

    if cleaned in CURRENCY_ALIASES:
        code = CURRENCY_ALIASES[cleaned]
        if code in CURRENCY_OPTIONS:
            return code

    return None


def _regex_parse(prompt: str) -> Dict:
    """
    Simple fallback parser if HF model is unavailable.
    Handles prompts like:
    - convert 100 usd to inr
    - 250 rupees to dollars
    """
    prompt_lower = prompt.lower().strip()

    amount_match = re.search(r"(\d+(\.\d+)?)", prompt_lower)
    amount = float(amount_match.group(1)) if amount_match else None

    normalized_text = prompt_lower
    for alias, code in CURRENCY_ALIASES.items():
        normalized_text = re.sub(rf"\b{re.escape(alias)}\b", code.lower(), normalized_text)

    codes_found = re.findall(r"\b[a-z]{3}\b", normalized_text)
    codes_found = [code.upper() for code in codes_found if code.upper() in CURRENCY_OPTIONS]

    from_currency = codes_found[0] if len(codes_found) >= 1 else None
    to_currency = codes_found[1] if len(codes_found) >= 2 else None

    return {
        "amount": amount,
        "from_currency": from_currency,
        "to_currency": to_currency
    }


def parse_conversion_prompt(prompt: str) -> Dict:
    """
    Use Hugging Face LLM to extract:
    {
      "amount": number,
      "from_currency": "USD",
      "to_currency": "INR"
    }

    Falls back to regex if AI parsing fails.
    """
    if not prompt or not prompt.strip():
        return {
            "amount": None,
            "from_currency": None,
            "to_currency": None,
            "error": "Prompt is empty."
        }

    if not HF_TOKEN:
        parsed = _regex_parse(prompt)
        parsed["warning"] = "HF_TOKEN not found. Used regex fallback parser."
        return parsed

    try:
        client = InferenceClient(api_key=HF_TOKEN)

        system_prompt = """
You extract currency conversion intent from the user's message.
Return ONLY valid JSON with this exact schema:
{
  "amount": number,
  "from_currency": "3-letter currency code",
  "to_currency": "3-letter currency code"
}

Rules:
- Use ISO 3-letter currency codes like USD, INR, EUR, GBP, JPY.
- If user says rupees -> INR
- dollars -> USD
- euros -> EUR
- pounds -> GBP
- yen -> JPY
- If any value is missing, use null
- Output only JSON, no explanation
"""

        user_prompt = f"Extract conversion details from: {prompt}"

        response = client.chat_completion(
            model=HF_MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            max_tokens=120,
            temperature=0.1
        )

        content = response.choices[0].message.content.strip()

        # Remove markdown code fences if present
        content = re.sub(r"^```json\s*", "", content)
        content = re.sub(r"^```\s*", "", content)
        content = re.sub(r"\s*```$", "", content)

        parsed = json.loads(content)

        parsed["from_currency"] = _normalize_currency(parsed.get("from_currency"))
        parsed["to_currency"] = _normalize_currency(parsed.get("to_currency"))

        if parsed.get("amount") is not None:
            parsed["amount"] = float(parsed["amount"])

        return parsed

    except Exception as e:
        parsed = _regex_parse(prompt)
        parsed["warning"] = f"AI parser fallback used because of error: {str(e)}"
        return parsed