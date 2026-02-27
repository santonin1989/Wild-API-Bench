import os
import sys
from abc import ABC, abstractmethod

# 尝试从 .env 文件加载环境变量
_env_path = os.path.join(os.path.dirname(__file__), '..', '.env')
if os.path.exists(_env_path):
    try:
        from dotenv import load_dotenv
        load_dotenv(_env_path)
    except ImportError:
        pass  # dotenv 未安装时静默跳过

from openai import OpenAI


class BaseLLMClient(ABC):
    """大模型客户端基类"""

    def __init__(
        self,
        api_key: str = None,
        base_url: str = None,
        default_model: str = None,
        env_key: str = None
    ):
        """
        初始化客户端
        
        Args:
            api_key: API Key，默认从环境变量读取
            base_url: API 基础 URL
            default_model: 默认模型名称
            env_key: 环境变量名
        """
        self._api_key = api_key
        self._base_url = base_url
        self._default_model = default_model
        self._env_key = env_key
        self._client = None

    def _get_api_key(self, api_key: str = None) -> str:
        """获取 API Key"""
        if api_key:
            return api_key
        if self._api_key:
            return self._api_key
        if self._env_key:
            return os.environ.get(self._env_key, "")
        return ""

    @property
    def client(self) -> OpenAI:
        """获取 OpenAI 客户端实例"""
        if self._client is None:
            api_key = self._get_api_key()
            if not api_key:
                raise ValueError(
                    f"API key is required. Set {self._env_key} environment variable "
                    "or pass api_key parameter."
                )
            self._client = OpenAI(
                api_key=api_key,
                base_url=self._base_url
            )
        return self._client

    def call(
        self,
        instruction: str,
        api_key: str = None,
        model: str = None,
        temperature: float = 0.7,
        max_tokens: int = 4096,
    ) -> str:
        """
        调用大模型 API 获取回复。

        Args:
            instruction: 给模型的指令/提示词
            api_key: API Key
            model: 模型名称
            temperature: 采样温度
            max_tokens: 最大生成 token 数

        Returns:
            模型生成的文本内容
        """
        model = model or self._default_model
        response = self.client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": instruction}],
            temperature=temperature,
            max_tokens=max_tokens,
            stream=False
        )
        return response.choices[0].message.content

    def call_stream(
        self,
        instruction: str,
        api_key: str = None,
        model: str = None,
        temperature: float = 0.7,
    ):
        """
        流式调用大模型 API。

        Args:
            instruction: 给模型的指令/提示词
            api_key: API Key
            model: 模型名称
            temperature: 采样温度

        Yields:
            模型生成的文本片段
        """
        model = model or self._default_model
        response = self.client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": instruction}],
            temperature=temperature,
            stream=True
        )

        for chunk in response:
            if chunk.choices and chunk.choices[0].delta.content:
                yield chunk.choices[0].delta.content


def build_code_generation_prompt(instruction: str) -> str:
    """构建代码生成的提示词模板。"""
    return f"""请根据以下任务描述生成 Python 代码。只输出代码，不要输出其他内容。

任务描述：
{instruction}

要求：
1. 只输出 Python 代码
2. 不要包含任何解释或注释
3. 代码应该可以直接运行
"""


def generate_code(client: BaseLLMClient, instruction: str, api_key: str = None) -> str:
    """
    生成代码的便捷函数。

    Args:
        client: LLM 客户端实例
        instruction: 代码生成任务描述
        api_key: API Key

    Returns:
        生成的 Python 代码字符串
    """
    prompt = build_code_generation_prompt(instruction)
    return client.call(prompt, api_key=api_key)
