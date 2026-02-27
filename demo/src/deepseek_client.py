import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.base_client import BaseLLMClient, generate_code as generate_code_helper

API_BASE_URL = "https://api.deepseek.com"
DEFAULT_MODEL = "deepseek-chat"


class DeepSeekClient(BaseLLMClient):
    """DeepSeek 客户端"""

    def __init__(self, api_key: str = None):
        super().__init__(
            api_key=api_key,
            base_url=API_BASE_URL,
            default_model=DEFAULT_MODEL,
            env_key="DEEPSEEK_API_KEY"
        )


def call_deepseek(
    instruction: str,
    model: str = DEFAULT_MODEL,
    temperature: float = 0.7,
    max_tokens: int = 4096,
) -> str:
    """调用 DeepSeek API"""
    client = DeepSeekClient()
    return client.call(instruction, model=model, temperature=temperature, max_tokens=max_tokens)


def generate_code(instruction: str) -> str:
    """生成代码的便捷函数"""
    client = DeepSeekClient()
    return generate_code_helper(client, instruction)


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
