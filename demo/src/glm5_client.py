import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.base_client import BaseLLMClient, generate_code

API_BASE_URL = "https://open.bigmodel.cn/api/paas/v4"
DEFAULT_MODEL = "glm-5"


class GLM5Client(BaseLLMClient):
    """智谱 GLM-5 客户端"""

    def __init__(self, api_key: str = None):
        super().__init__(
            api_key=api_key,
            base_url=API_BASE_URL,
            default_model=DEFAULT_MODEL,
            env_key="ZHIPU_API_KEY"
        )


def call_glm5(
    instruction: str,
    api_key: str = None,
    model: str = DEFAULT_MODEL,
    temperature: float = 0.7,
    max_tokens: int = 4096,
) -> str:
    """调用智谱 GLM-5 API"""
    client = GLM5Client(api_key)
    return client.call(instruction, model=model, temperature=temperature, max_tokens=max_tokens)


def call_glm5_stream(
    instruction: str,
    api_key: str = None,
    model: str = DEFAULT_MODEL,
    temperature: float = 0.7,
):
    """流式调用智谱 GLM-5 API"""
    client = GLM5Client(api_key)
    return client.call_stream(instruction, model=model, temperature=temperature)


def generate_code_func(instruction: str, api_key: str = None) -> str:
    """生成代码的便捷函数"""
    client = GLM5Client(api_key)
    return generate_code(client, instruction)


if __name__ == "__main__":
    import sys

    api_key = __import__('os').environ.get("ZHIPU_API_KEY", "")

    if not api_key:
        print("错误: 未设置 ZHIPU_API_KEY")
        print("")
        print("请选择以下方式之一配置 API Key:")
        print("1. 设置环境变量: export ZHIPU_API_KEY='your-key'")
        print("2. 在 demo/.env 文件中添加: ZHIPU_API_KEY='your-key'")
        print("3. 直接传入参数调用函数")
        sys.exit(1)

    test_instruction = "实现一个函数，计算两个数的和。"

    print("测试调用 GLM-5 API...")
    try:
        result = generate_code_func(test_instruction)
        print("生成的代码:")
        print(result)
    except Exception as e:
        print(f"错误: {e}")
