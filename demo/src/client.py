import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import src
from openai import OpenAI


MODELS = {
    "glm5": {
        "base_url": "https://open.bigmodel.cn/api/paas/v4",
        "default_model": "glm-5",
        "env_key": "ZHIPU_API_KEY",
    },
    "deepseek": {
        "base_url": "https://api.deepseek.com",
        "default_model": "deepseek-chat",
        "env_key": "DEEPSEEK_API_KEY",
    },
    "kimi": {
        "base_url": "https://api.moonshot.cn/v1",
        "default_model": "kimi-k2.5",
        "env_key": "MOONSHOT_API_KEY",
    },
    "gemini": {
        "base_url": None,  # 使用 google-genai SDK
        "default_model": "gemini-2.5-flash",
        "env_key": "GEMINI_API_KEY",
    },
}


def get_client(model: str, model_version: str = None):
    """
    获取指定模型的 generate_code 函数。
    
    Args:
        model: 模型名称 (glm5, deepseek, kimi, gemini)
        model_version: 可选的模型版本，如 kimi-k2.5
    
    Returns:
        generate_code 函数
    """
    model = model.lower()
    if model not in MODELS:
        raise ValueError(f"不支持的模型: {model}. 支持的模型: {list(MODELS.keys())}")
    
    config = MODELS[model]
    default_model = model_version or config["default_model"]
    env_key = config["env_key"]
    
    if model == "gemini":
        from google import genai
        
        def generate_code(instruction: str) -> str:
            api_key = os.environ.get(env_key, "")
            if not api_key:
                raise ValueError(f"API key is required. Set {env_key} environment variable.")
            
            client = genai.Client(api_key=api_key)
            response = client.models.generate_content(
                model=default_model,
                contents=_build_prompt(instruction),
            )
            return response.text
    else:
        def generate_code(instruction: str) -> str:
            api_key = os.environ.get(env_key, "")
            if not api_key:
                raise ValueError(f"API key is required. Set {env_key} environment variable.")
            
            client = OpenAI(api_key=api_key, base_url=config["base_url"])
            response = client.chat.completions.create(
                model=default_model,
                messages=[{"role": "user", "content": _build_prompt(instruction)}],
            )
            return response.choices[0].message.content
    
    return generate_code


def _build_prompt(instruction: str) -> str:
    return f"""请根据以下任务描述生成 Python 代码。只输出代码，不要输出其他内容。

任务描述：
{instruction}

要求：
1. 只输出 Python 代码
2. 不要包含任何解释或注释
3. 代码应该可以直接运行
"""


def test_client(model: str, model_version: str = None):
    test_instruction = "实现一个函数，计算两个数的和。"
    generate_func = get_client(model, model_version)

    print(f"测试调用 {model} API...")
    try:
        result = generate_func(test_instruction)
        print("生成的代码:")
        print(result)
    except ValueError as e:
        print(f"错误: {e}")
        print("")
        config = MODELS[model]
        print(f"请设置环境变量: export {config['env_key']}='your-key'")
        sys.exit(1)
    except Exception as e:
        print(f"错误: {e}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法: python client.py <model> [model_version]")
        print(f"支持的模型: {list(MODELS.keys())}")
        print("示例: python client.py kimi")
        print("示例: python client.py kimi kimi-k2.5")
        sys.exit(1)
    
    model = sys.argv[1]
    model_version = sys.argv[2] if len(sys.argv) > 2 else None
    test_client(model, model_version)
