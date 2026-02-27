import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import src
from openai import OpenAI

API_BASE_URL = "https://api.deepseek.com"
DEFAULT_MODEL = "deepseek-chat"


def _build_prompt(instruction: str) -> str:
    return f"""请根据以下任务描述生成 Python 代码。只输出代码，不要输出其他内容。

任务描述：
{instruction}

要求：
1. 只输出 Python 代码
2. 不要包含任何解释或注释
3. 代码应该可以直接运行
"""


def generate_code(instruction: str) -> str:
    """生成代码"""
    api_key = os.environ.get("DEEPSEEK_API_KEY", "")
    if not api_key:
        raise ValueError("API key is required. Set DEEPSEEK_API_KEY environment variable.")

    client = OpenAI(api_key=api_key, base_url=API_BASE_URL)
    response = client.chat.completions.create(
        model=DEFAULT_MODEL,
        messages=[{"role": "user", "content": _build_prompt(instruction)}],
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
