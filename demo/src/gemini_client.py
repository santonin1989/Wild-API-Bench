import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.base_client import build_code_generation_prompt

API_BASE_URL = "https://generativelanguage.googleapis.com/"
DEFAULT_MODEL = "gemini-2.5-flash"


def generate_code(instruction: str) -> str:
    """生成代码的便捷函数"""
    from google import genai
    
    api_key = os.environ.get("GEMINI_API_KEY", "")
    if not api_key:
        raise ValueError("API key is required. Set GEMINI_API_KEY environment variable.")
    
    client = genai.Client(api_key=api_key)
    
    prompt = build_code_generation_prompt(instruction)
    response = client.models.generate_content(
        model=DEFAULT_MODEL,
        contents=prompt,
    )
    
    return response.text


if __name__ == "__main__":
    test_instruction = "实现一个函数，计算两个数的和。"

    print("测试调用 Gemini API...")
    try:
        result = generate_code(test_instruction)
        print("生成的代码:")
        print(result)
    except ValueError as e:
        print(f"错误: {e}")
        print("")
        print("请选择以下方式之一配置 API Key:")
        print("1. 设置环境变量: export GEMINI_API_KEY='your-key'")
        print("2. 在 demo/.env 文件中添加: GEMINI_API_KEY='your-key'")
        sys.exit(1)
    except Exception as e:
        print(f"错误: {e}")
