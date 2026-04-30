"""
共享测试工具函数
集中管理通用的打印、断言和格式化逻辑
"""

from typing import Any, Dict, List


# ==================== 打印工具 ====================

def print_header(title: str, width: int = 80) -> None:
    """打印章节标题。"""
    print("=" * width)
    print(title)
    print("=" * width)


def print_result(label: str, value: Any, fmt: str = "") -> None:
    """打印格式化的测试结果。"""
    if fmt:
        print(f"✅ {label}: {value:{fmt}}")
    else:
        print(f"✅ {label}: {value}")


def print_assert(condition: bool, message: str) -> None:
    """断言并打印结果。"""
    assert condition, message
    print(f"✅ {message}")


def print_summary(success: bool = True) -> None:
    """打印测试总结横幅。"""
    print("\n" + "=" * 80)
    print("🎉 所有测试通过！" if success else "❌ 测试失败！")
    print("=" * 80)


# ==================== 断言工具 ====================

def assert_state_has_keys(state: Dict[str, Any], keys: List[str]) -> None:
    """验证状态字典包含指定键。"""
    for key in keys:
        assert key in state, f"状态应包含 '{key}'"


def assert_non_empty(value: Any, name: str) -> None:
    """验证值非空。"""
    if isinstance(value, (dict, list)):
        assert len(value) > 0, f"{name} 不应为空"
    else:
        assert value, f"{name} 不应为空/零"


# ==================== 数据格式化 ====================

def format_bar(ratio: float, width: int = 30) -> str:
    """生成进度条字符串。"""
    return "█" * int(ratio * width)


def format_pain_points(pain_points: Dict[str, float]) -> str:
    """格式化痛点数据为可读字符串。"""
    lines: List[str] = []
    for pain, ratio in sorted(pain_points.items(), key=lambda x: x[1], reverse=True):
        level = "🔴 主要痛点" if ratio > 0.50 else "🟡 次要痛点"
        lines.append(f"  {level} {pain}: {ratio*100:.0f}% {format_bar(ratio)}")
    return "\n".join(lines)


def format_price_distribution(dist: Dict[str, float]) -> str:
    """格式化价格带分布为可读字符串。"""
    lines: List[str] = []
    for band, ratio in dist.items():
        note = "← 红海区间" if ratio > 0.50 else "← 有机会"
        lines.append(f"  {band}: {ratio*100:.0f}% {format_bar(ratio)} {note}")
    return "\n".join(lines)
