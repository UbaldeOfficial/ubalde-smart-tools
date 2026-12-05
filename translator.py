"""Text translation service for Ubalde Smart Tools."""

import os
from typing import Optional

import requests


class TranslationError(Exception):
    """Raised when translation cannot be completed."""


def translate_text(
    text: str,
    source_language: str,
    target_language: str,
    timeout: float = 10.0,
) -> str:
    """Translate text using MyMemory with clear network error handling."""
    source = text.strip()
    if not source:
        raise TranslationError("Enter text to translate.")
    if source_language == target_language:
        return source

    api_key = os.getenv("TRANSLATE_API_KEY", "")
    endpoint = "https://api.mymemory.translated.net/get"
    params = {
        "q": source,
        "langpair": f"{source_language}|{target_language}",
    }
    if api_key:
        params["key"] = api_key

    try:
        response = requests.get(endpoint, params=params, timeout=timeout)
        response.raise_for_status()
    except requests.exceptions.Timeout:
        raise TranslationError("Translation timed out. Check your connection.")
    except requests.exceptions.ConnectionError:
        raise TranslationError("No internet connection.")
    except requests.exceptions.HTTPError as error:
        raise TranslationError(f"Translation service HTTP error: {error}")
    except requests.exceptions.RequestException as error:
        raise TranslationError(f"Translation request failed: {error}")

    try:
        payload = response.json()
        result = payload.get("responseData", {}).get("translatedText")
        if not result:
            raise TranslationError("The translation service returned no text.")
        return str(result)
    except (TypeError, ValueError):
        raise TranslationError("The translation service returned invalid data.")
