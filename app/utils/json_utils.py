"""
DreamCraft AI - JSON Utilities
Safe JSON parsing with markdown fence stripping and retry support.
"""
import json
import re
from typing import Any, Optional


def extract_json_block(text: str) -> str:
    """
    Extract JSON content from a Gemini response.
    Handles ```json ... ``` and ``` ... ``` markdown fences,
    as well as raw JSON strings.
    """
    # Try to extract JSON from a markdown code block
    fence_pattern = r"```(?:json)?\s*\n?([\s\S]*?)\n?```"
    match = re.search(fence_pattern, text, re.IGNORECASE)
    if match:
        return match.group(1).strip()

    # Try to find raw JSON object or array
    json_pattern = r"(\{[\s\S]*\}|\[[\s\S]*\])"
    match = re.search(json_pattern, text)
    if match:
        return match.group(1).strip()

    return text.strip()


def safe_parse_json(text: str) -> Optional[dict[str, Any]]:
    """
    Safely parse JSON from a string.
    Strips markdown fences and handles common Gemini formatting quirks.
    Returns None if parsing fails.
    """
    if not text or not text.strip():
        return None

    cleaned = extract_json_block(text)

    try:
        result = json.loads(cleaned)
        if isinstance(result, (dict, list)):
            return result
        return None
    except json.JSONDecodeError:
        # Try a second pass: remove trailing commas (common Gemini mistake)
        try:
            # Remove trailing commas before } or ]
            fixed = re.sub(r",\s*([}\]])", r"\1", cleaned)
            result = json.loads(fixed)
            if isinstance(result, (dict, list)):
                return result
        except json.JSONDecodeError:
            pass

    return None


def to_json_string(data: Any) -> str:
    """Serialize data to a JSON string."""
    return json.dumps(data, ensure_ascii=False, default=str)


def from_json_string(text: str) -> Any:
    """Deserialize a JSON string to Python object."""
    if not text:
        return None
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return None
