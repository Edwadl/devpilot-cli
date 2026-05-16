"""
AI API 统一调用层

提供对 OpenAI 及兼容 API（如 DeepSeek）的统一调用接口，
支持自定义 base_url、模型选择和流式输出。
"""

import json
import httpx
from typing import Optional, Generator

from devpilot.config import ConfigManager


class AIClient:
    """AI 大模型统一调用客户端

    支持 OpenAI 官方 API 及所有兼容 OpenAI 协议的第三方服务
    （如 DeepSeek、Moonshot、GLM 等），通过 base_url 配置切换。

    Attributes:
        config: 配置管理器实例，用于读取 API Key、模型等配置
    """

    # 默认模型配置
    DEFAULT_MODEL = "gpt-4o-mini"
    DEFAULT_BASE_URL = "https://api.openai.com/v1"
    DEFAULT_MAX_TOKENS = 4096
    DEFAULT_TEMPERATURE = 0.7

    def __init__(self, config: Optional[ConfigManager] = None):
        """初始化 AI 客户端

        Args:
            config: 配置管理器实例，为 None 时自动创建默认实例
        """
        self.config = config or ConfigManager()

    def _get_headers(self) -> dict:
        """构建请求头

        Returns:
            包含认证信息的请求头字典
        """
        api_key = self.config.get("api_key")
        if not api_key:
            raise ValueError(
                "未配置 API Key。请运行 `devpilot config --init` 或设置环境变量 DEVPILOT_API_KEY"
            )
        return {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        }

    def _get_base_url(self) -> str:
        """获取 API 基础 URL

        Returns:
            API 基础 URL 字符串
        """
        return self.config.get("base_url") or self.DEFAULT_BASE_URL

    def _get_model(self) -> str:
        """获取当前使用的模型名称

        Returns:
            模型名称字符串
        """
        return self.config.get("model") or self.DEFAULT_MODEL

    def chat(
        self,
        messages: list[dict],
        model: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
    ) -> str:
        """发送聊天请求并获取完整回复

        Args:
            messages: 消息列表，格式为 [{"role": "system/user/assistant", "content": "..."}]
            model: 模型名称，为 None 时使用配置中的模型
            temperature: 生成温度，为 None 时使用默认值
            max_tokens: 最大生成 token 数，为 None 时使用默认值

        Returns:
            AI 模型的完整回复文本

        Raises:
            ValueError: 未配置 API Key 时抛出
            ConnectionError: API 请求失败时抛出
        """
        headers = self._get_headers()
        base_url = self._get_base_url().rstrip("/")

        payload = {
            "model": model or self._get_model(),
            "messages": messages,
            "temperature": temperature if temperature is not None else self.DEFAULT_TEMPERATURE,
            "max_tokens": max_tokens or self.DEFAULT_MAX_TOKENS,
        }

        url = f"{base_url}/chat/completions"

        try:
            with httpx.Client(timeout=120.0) as client:
                response = client.post(url, headers=headers, json=payload)
                response.raise_for_status()
                data = response.json()
                return data["choices"][0]["message"]["content"]
        except httpx.HTTPStatusError as e:
            error_detail = ""
            try:
                error_detail = e.response.json().get("error", {}).get("message", "")
            except Exception:
                error_detail = e.response.text
            raise ConnectionError(
                f"API 请求失败 (HTTP {e.response.status_code}): {error_detail}"
            ) from e
        except httpx.ConnectError as e:
            raise ConnectionError(
                f"无法连接到 API 服务 ({base_url})，请检查 base_url 配置和网络连接"
            ) from e
        except httpx.TimeoutException as e:
            raise ConnectionError("API 请求超时，请稍后重试") from e
        except KeyError as e:
            raise ConnectionError(f"API 返回格式异常: {e}") from e

    def chat_stream(
        self,
        messages: list[dict],
        model: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
    ) -> Generator[str, None, None]:
        """发送聊天请求并流式获取回复

        适用于需要实时显示 AI 输出的场景，逐 token 返回结果。

        Args:
            messages: 消息列表
            model: 模型名称
            temperature: 生成温度
            max_tokens: 最大生成 token 数

        Yields:
            AI 模型逐步生成的文本片段
        """
        headers = self._get_headers()
        base_url = self._get_base_url().rstrip("/")

        payload = {
            "model": model or self._get_model(),
            "messages": messages,
            "temperature": temperature if temperature is not None else self.DEFAULT_TEMPERATURE,
            "max_tokens": max_tokens or self.DEFAULT_MAX_TOKENS,
            "stream": True,
        }

        url = f"{base_url}/chat/completions"

        try:
            with httpx.Client(timeout=120.0) as client:
                with client.stream("POST", url, headers=headers, json=payload) as response:
                    response.raise_for_status()
                    for line in response.iter_lines():
                        if not line or not line.startswith("data: "):
                            continue
                        data_str = line[6:]  # 去掉 "data: " 前缀
                        if data_str.strip() == "[DONE]":
                            break
                        try:
                            data = json.loads(data_str)
                            delta = data["choices"][0].get("delta", {})
                            content = delta.get("content", "")
                            if content:
                                yield content
                        except (json.JSONDecodeError, KeyError, IndexError):
                            continue
        except httpx.HTTPStatusError as e:
            raise ConnectionError(
                f"API 流式请求失败 (HTTP {e.response.status_code})"
            ) from e
        except httpx.ConnectError as e:
            raise ConnectionError(
                f"无法连接到 API 服务 ({base_url})，请检查 base_url 配置和网络连接"
            ) from e

    def quick_chat(
        self,
        system_prompt: str,
        user_message: str,
        temperature: Optional[float] = None,
    ) -> str:
        """快捷聊天接口

        封装了常用的 system + user 双消息模式，简化调用。

        Args:
            system_prompt: 系统提示词，定义 AI 的角色和行为
            user_message: 用户消息，即需要 AI 处理的内容
            temperature: 生成温度

        Returns:
            AI 模型的回复文本
        """
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message},
        ]
        return self.chat(messages, temperature=temperature)
