import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import src
from google import genai
from src.utils import _build_prompt, test_client

DEFAULT_MODEL = "gemini-2.5-flash"
ENV_KEY = "GEMINI_API_KEY"


def generate_code(instruction: str) -> str:
    api_key = os.environ.get(ENV_KEY, "")
    if not api_key:
        raise ValueError(f"API key is required. Set {ENV_KEY} environment variable.")

    client = genai.Client(api_key=api_key)
    response = client.models.generate_content(
        model=DEFAULT_MODEL,
        contents=_build_prompt(instruction),
    )
    return response.text


if __name__ == "__main__":
    test_client("Gemini", generate_code)
