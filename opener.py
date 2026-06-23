"""
Generates a personalized one-line cold-email opener for a lead.

Two modes, controlled by USE_MOCK below:
- Mock mode: returns a hardcoded placeholder, no API call, free and instant.
  Useful for testing the rest of the pipeline/UI without burning rate limits.
- Real mode: calls Groq's API to generate a real personalized opener.

Groq's API is OpenAI-compatible, so we use the official `openai` library
pointed at Groq's base_url instead of OpenAI's. Switching to a different
OpenAI-compatible provider later only means changing GROQ_BASE_URL,
GROQ_MODEL, and the API key - the rest of this file stays the same.
"""

import os

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

USE_MOCK = False

GROQ_BASE_URL = "https://api.groq.com/openai/v1"
GROQ_MODEL = "openai/gpt-oss-20b"

_client = None


def _get_client() -> OpenAI:
    """Create the API client once and reuse it across leads instead of
    reconnecting on every single call."""
    global _client
    if _client is None:
        _client = OpenAI(api_key=os.environ["GROQ_API_KEY"], base_url=GROQ_BASE_URL)
    return _client


def generate_opener(name: str, company: str, description: str) -> str:
    """
    Return a one-line cold-email opener for a lead.

    Args:
        name: The lead's first/full name, e.g. "Jane Doe"
        company: The lead's company name, e.g. "Acme Robotics"
        description: A short description of what the company does,
            scraped from their homepage

    Returns:
        A single-sentence opener string.
    """
    if USE_MOCK:
        return f"Hi {name}, I came across {company} and loved what you're building."

    client = _get_client()

    prompt = (
        f"Write one short, natural-sounding cold email opener sentence for "
        f"{name} at {company}. Here is what the company does: {description}\n\n"
        "Reply with only the opener sentence itself - no greeting, no "
        "signature, no quotation marks."
    )

    response = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=[{"role": "user", "content": prompt}],
        max_tokens=250,
        temperature=0.7,
        reasoning_effort="low",
    )

    return response.choices[0].message.content.strip()
