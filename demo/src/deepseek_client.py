import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import src
from openai import OpenAI
from src.utils import _build_prompt, test_client

API_BASE_URL = "https://api.deepseek.com"
DEFAULT_MODEL = "deepseek-chat"
ENV_KEY = "DEEPSEEK_API_KEY"


def generate_code(instruction: str) -> str:
    api_key = os.environ.get(ENV_KEY, "")
    if not api_key:
        raise ValueError(f"API key is required. Set {ENV_KEY} environment variable.")

    client = OpenAI(api_key=api_key, base_url=API_BASE_URL)
    response = client.chat.completions.create(
        model=DEFAULT_MODEL,
        messages=[{"role": "user", "content": _build_prompt(instruction)}],
    )
    return response.choices[0].message.content


if __name__ == "__main__":
    test_client("DeepSeek", generate_code)
