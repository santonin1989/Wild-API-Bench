import json
import os
import sys

# 尝试从 .env 文件加载环境变量
_env_path = os.path.join(os.path.dirname(__file__), '..', '.env')
if os.path.exists(_env_path):
    try:
        from dotenv import load_dotenv
        load_dotenv(_env_path)
    except ImportError:
        pass  # dotenv 未安装时静默跳过

import requests

ZHIPU_API_KEY = os.environ.get("ZHIPU_API_KEY", "")
API_BASE_URL = "https://open.bigmodel.cn/api/paas/v4"
DEFAULT_MODEL = "glm-5"


def call_glm5(
    instruction: str,
    api_key: str = None,
    model: str = DEFAULT_MODEL,
    temperature: float = 0.7,
    max_tokens: int = 4096,
) -> str:
    """
    调用智谱 GLM-5 API 获取模型回复。

    Args:
        instruction: 给模型的指令/提示词
        api_key: 智谱 API Key，默认从环境变量 ZHIPU_API_KEY 读取
        model: 模型名称，默认 glm-5
        temperature: 采样温度，控制随机性
        max_tokens: 最大生成 token 数

    Returns:
        模型生成的文本内容
    """
    if not api_key:
        api_key = ZHIPU_API_KEY
    if not api_key:
        raise ValueError("API key is required. Set ZHIPU_API_KEY environment variable or pass api_key parameter.")

    url = f"{API_BASE_URL}/chat/completions"

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }

    payload = {
        "model": model,
        "messages": [
            {"role": "user", "content": instruction}
        ],
        "temperature": temperature,
        "max_tokens": max_tokens
    }

    response = requests.post(url, headers=headers, json=payload, timeout=120)

    if response.status_code != 200:
        raise Exception(f"API调用失败: {response.status_code}, {response.text}")

    result = response.json()
    return result["choices"][0]["message"]["content"]


def call_glm5_stream(
    instruction: str,
    api_key: str = None,
    model: str = DEFAULT_MODEL,
    temperature: float = 0.7,
):
    """
    流式调用智谱 GLM-5 API。

    Args:
        instruction: 给模型的指令/提示词
        api_key: 智谱 API Key
        model: 模型名称
        temperature: 采样温度

    Yields:
        模型生成的文本片段
    """
    if not api_key:
        api_key = ZHIPU_API_KEY
    if not api_key:
        raise ValueError("API key is required.")

    url = f"{API_BASE_URL}/chat/completions"

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }

    payload = {
        "model": model,
        "messages": [
            {"role": "user", "content": instruction}
        ],
        "temperature": temperature,
        "stream": True
    }

    response = requests.post(url, headers=headers, json=payload, stream=True, timeout=120)

    if response.status_code != 200:
        raise Exception(f"API调用失败: {response.status_code}")

    for line in response.iter_lines():
        if line:
            line = line.decode('utf-8')
            if line.startswith('data: '):
                data = line[6:]
                if data == '[DONE]':
                    break
                chunk = json.loads(data)
                if 'choices' in chunk and chunk['choices']:
                    delta = chunk['choices'][0].get('delta', {})
                    if 'content' in delta:
                        yield delta['content']


def build_code_generation_prompt(instruction: str) -> str:
    """
    构建代码生成的提示词模板。
    """
    return f"""请根据以下任务描述生成 Python 代码。只输出代码，不要输出其他内容。

任务描述：
{instruction}

要求：
1. 只输出 Python 代码
2. 不要包含任何解释或注释
3. 代码应该可以直接运行
"""


def generate_code(instruction: str, api_key: str = None) -> str:
    """
    生成代码的便捷函数。

    Args:
        instruction: 代码生成任务描述
        api_key: API Key

    Returns:
        生成的 Python 代码字符串
    """
    prompt = build_code_generation_prompt(instruction)
    return call_glm5(prompt, api_key)


if __name__ == "__main__":
    api_key = os.environ.get("ZHIPU_API_KEY", "")
    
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
        result = generate_code(test_instruction)
        print("生成的代码:")
        print(result)
    except Exception as e:
        print(f"错误: {e}")
