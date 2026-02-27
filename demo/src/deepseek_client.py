import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from openai import OpenAI
from src.base_client import build_code_generation_prompt

API_BASE_URL = "https://api.deepseek.com"
DEFAULT_MODEL = "deepseek-chat"


def call_deepseek(
    instruction: str,
    model: str = DEFAULT_MODEL,
    temperature: float = 0.7,
    max_tokens: int = 4096,
) -> str:
    """调用 DeepSeek API"""
    api_key = os.environ.get("DEEPSEEK_API_KEY", "")
    if not api_key:
        raise ValueError("API key is required. Set DEEPSEEK_API_KEY environment variable.")

    client = OpenAI(api_key=api_key, base_url=API_BASE_URL)
    response = client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": instruction}],
        temperature=temperature,
        max_tokens=max_tokens,
    )
    return response.choices[0].message.content


def generate_code(instruction: str) -> str:
    """生成代码的便捷函数"""
    api_key = os.environ.get("DEEPSEEK_API_KEY", "")
    if not api_key:
        raise ValueError("API key is required. Set DEEPSEEK_API_KEY environment variable.")

    client = OpenAI(api_key=api_key, base_url=API_BASE_URL)
    prompt = build_code_generation_prompt(instruction)
    response = client.chat.completions.create(
        model=DEFAULT_MODEL,
        messages=[{"role": "user", "content": prompt}],
    )
    return response.choices[0].message.content


if __name__ == "__main__":
    test_instruction = "实现一个函数，计算两个数的和。"

    print("测试调用 DeepSeek API...")
    try:
        result = generate_code(test_instruction)
        print("生成的代码:")
        print(result)
    except ValueError as e:
        print(f"错误: {e}")
        print("")
        print("请选择以下方式之一配置 API Key:")
        print("1. 设置环境变量: export DEEPSEEK_API_KEY='your-key'")
        print("2. 在 demo/.env 文件中添加: DEEPSEEK_API_KEY='your-key'")
        sys.exit(1)
    except Exception as e:
        print(f"错误: {e}")
