"""
配置管理模块
从 config.yaml 加载配置，提供 get_config() 函数供全局使用
"""

import os
import yaml
from typing import Any, Dict


_config: Dict[str, Any] | None = None


def _load_config() -> Dict[str, Any]:
    """加载 config.yaml 文件"""
    config_path = os.path.join(os.path.dirname(__file__), "config.yaml")
    with open(config_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def get_config(key: str | None = None, default: Any = None) -> Any:
    """
    获取配置项，支持点号分隔的嵌套路径

    用法:
        get_config()                     # 返回完整配置字典
        get_config("exchange_rate")      # 从 general 获取汇率
        get_config("market_insight.scoring.passing_score")  # 嵌套路径
        get_config("nonexistent", 100)   # 不存在则返回默认值

    说明:
        顶层 key 会直接在根字典中查找，若不存在则降级到 general 段查找。
        带点号的 key 按嵌套路径依次查找。
    """
    global _config
    if _config is None:
        _config = _load_config()

    if key is None:
        return _config

    # 先按点号路径查找
    parts = key.split(".")
    value = _config
    for part in parts:
        if isinstance(value, dict) and part in value:
            value = value[part]
        else:
            value = None
            break

    if value is not None:
        return value

    # 顶层key不存时，退到 general 段
    if len(parts) == 1 and "general" in _config and key in _config["general"]:
        return _config["general"][key]

    return default
