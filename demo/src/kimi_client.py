import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.base_client import build_code_generation_prompt

API_BASE_URL = "https://api.moonshot.cn/v1"
DEFAULT_MODEL = "kimi-k2.5"


def generate_code(instruction: str) -> str:
    """生成代码的便捷函数"""
    from openai import OpenAI
    
    api_key = os.environ.get("MOONSHOT_API_KEY", "")
    print(api_key)
    if not api_key:
        raise ValueError("API key is required. Set MOONSHOT_API_KEY environment variable.")
    
    client = OpenAI(
        api_key=api_key,
        base_url=API_BASE_URL
    )
    
    prompt = build_code_generation_prompt(instruction)
    response = client.chat.completions.create(
        model=DEFAULT_MODEL,
        messages=[{"role": "user", "content": prompt}],
    )
    
    return response.choices[0].message.content


if __name__ == "__main__":
    test_instruction = "实现一个函数，计算两个数的和。"

    print("测试调用 Kimi API...")
    try:
        result = generate_code(test_instruction)
        print("生成的代码:")
        print(result)
    except ValueError as e:
        print(f"错误: {e}")
        print("")
        print("请选择以下方式之一配置 API Key:")
        print("1. 设置环境变量: export MOONSHOT_API_KEY='your-key'")
        print("2. 在 demo/.env 文件中添加: MOONSHOT_API_KEY='your-key'")
        sys.exit(1)
    except Exception as e:
        print(f"错误: {e}")
