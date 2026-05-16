"""
配置管理模块

管理 DevPilot 的全局配置，包括 API Key、模型选择、base_url 等。
配置文件存储在用户主目录的 ~/.devpilot/config.json 中。
同时支持通过环境变量覆盖配置项。
"""

import json
import os
from pathlib import Path
from typing import Optional, Any


class ConfigManager:
    """DevPilot 配置管理器

    配置优先级：环境变量 > 配置文件 > 默认值

    支持的环境变量：
        - DEVPILOT_API_KEY: API 密钥
        - DEVPILOT_BASE_URL: API 基础 URL
        - DEVPILOT_MODEL: 默认模型名称

    Attributes:
        config_dir: 配置文件目录路径
        config_file: 配置文件路径
    """

    # 环境变量到配置键的映射
    ENV_MAPPING = {
        "DEVPILOT_API_KEY": "api_key",
        "DEVPILOT_BASE_URL": "base_url",
        "DEVPILOT_MODEL": "model",
    }

    def __init__(self):
        """初始化配置管理器，确保配置目录存在"""
        self.config_dir = Path.home() / ".devpilot"
        self.config_file = self.config_dir / "config.json"
        self.config_dir.mkdir(parents=True, exist_ok=True)

    def _load_config(self) -> dict:
        """从配置文件加载配置

        Returns:
            配置字典，文件不存在时返回空字典
        """
        if not self.config_file.exists():
            return {}
        try:
            with open(self.config_file, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            return {}

    def _save_config(self, config: dict) -> None:
        """将配置保存到文件

        Args:
            config: 要保存的配置字典
        """
        with open(self.config_file, "w", encoding="utf-8") as f:
            json.dump(config, f, indent=2, ensure_ascii=False)

    def get(self, key: str, default: Any = None) -> Any:
        """获取配置项

        优先从环境变量读取，其次从配置文件读取，最后返回默认值。

        Args:
            key: 配置键名
            default: 默认值

        Returns:
            配置项的值
        """
        # 1. 优先检查环境变量
        for env_key, config_key in self.ENV_MAPPING.items():
            if config_key == key:
                env_value = os.environ.get(env_key)
                if env_value:
                    return env_value

        # 2. 从配置文件读取
        config = self._load_config()
        return config.get(key, default)

    def set(self, key: str, value: Any) -> None:
        """设置配置项

        Args:
            key: 配置键名
            value: 配置值
        """
        config = self._load_config()
        config[key] = value
        self._save_config(config)

    def delete(self, key: str) -> bool:
        """删除配置项

        Args:
            key: 配置键名

        Returns:
            是否成功删除（键不存在时返回 False）
        """
        config = self._load_config()
        if key in config:
            del config[key]
            self._save_config(config)
            return True
        return False

    def list_all(self) -> dict:
        """列出所有配置项

        注意：API Key 会被脱敏处理，仅显示前8位和后4位。

        Returns:
            配置字典（敏感信息已脱敏）
        """
        config = self._load_config()
        result = {}
        for key, value in config.items():
            if key == "api_key" and isinstance(value, str) and len(value) > 12:
                # 脱敏处理：仅显示前8位和后4位
                result[key] = f"{value[:8]}...{value[-4:]}"
            else:
                result[key] = value
        return result

    def is_configured(self) -> bool:
        """检查是否已完成基本配置（至少配置了 API Key）

        Returns:
            是否已配置 API Key
        """
        return bool(self.get("api_key"))

    def init_config(
        self,
        api_key: str,
        base_url: Optional[str] = None,
        model: Optional[str] = None,
    ) -> None:
        """初始化配置

        首次使用时调用，设置 API Key 和可选的模型配置。

        Args:
            api_key: API 密钥
            base_url: API 基础 URL，为 None 时使用 OpenAI 默认地址
            model: 默认模型名称，为 None 时使用 gpt-4o-mini
        """
        self.set("api_key", api_key)
        if base_url:
            self.set("base_url", base_url)
        if model:
            self.set("model", model)
