import os
import sys

def _build_prompt(instruction: str) -> str:
    return f"""请根据以下任务描述生成 Python 代码。只输出代码，不要输出其他内容。

任务描述：
{instruction}

要求：
1. 只输出 Python 代码
2. 不要包含任何解释或注释
3. 代码应该可以直接运行
"""


def test_client(client_name: str, generate_func):
    test_instruction = "实现一个函数，计算两个数的和。"

    print(f"测试调用 {client_name}...")
    try:
        result = generate_func(test_instruction)
        print("生成的代码:")
        print(result)
    except ValueError as e:
        print(f"错误: {e}")
        print("")
        print("请选择以下方式之一配置 API Key:")
        env_key = _get_env_key(client_name)
        print(f"1. 设置环境变量: export {env_key}='your-key'")
        print(f"2. 在 demo/.env 文件中添加: {env_key}='your-key'")
        sys.exit(1)
    except Exception as e:
        print(f"错误: {e}")


def _get_env_key(client_name: str) -> str:
    keys = {
        "GLM-5": "ZHIPU_API_KEY",
        "DeepSeek": "DEEPSEEK_API_KEY",
        "Gemini": "GEMINI_API_KEY",
        "Kimi": "MOONSHOT_API_KEY",
    }
    return keys.get(client_name, "API_KEY")
