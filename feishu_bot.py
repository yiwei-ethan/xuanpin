"""
飞书机器人集成模块
支持通过飞书自定义机器人 Webhook 发送选品决策分析报告
"""

import base64
import hashlib
import hmac
import json
import logging
import time
from typing import Any, Dict, List, Optional
from urllib.error import URLError
from urllib.request import Request, urlopen

logger = logging.getLogger(__name__)


def _sign(sign_key: str) -> tuple:
    """
    计算飞书自定义机器人签名

    算法（飞书官方）:
      string_to_sign = timestamp + "\\n" + sign_key
      sign = Base64(HMAC-SHA256(string_to_sign, ""))  # string_to_sign 作为 key，空消息

    Returns:
        (timestamp, sign) 元组
    """
    timestamp = int(time.time())
    string_to_sign = f"{timestamp}\n{sign_key}"
    h = hmac.new(
        string_to_sign.encode("utf-8"),
        digestmod=hashlib.sha256,
    )
    sign = base64.b64encode(h.digest()).decode("utf-8")
    return timestamp, sign


def _sign_payload(payload: dict, sign_key: Optional[str]) -> dict:
    """如果提供了签名密钥，为 payload 添加 timestamp 和 sign 字段"""
    if sign_key:
        timestamp, sign = _sign(sign_key)
        payload["timestamp"] = str(timestamp)
        payload["sign"] = sign
    return payload


def send_text(webhook_url: str, text: str, sign_key: Optional[str] = None) -> bool:
    """发送纯文本消息到飞书"""
    payload = {
        "msg_type": "text",
        "content": {"text": text},
    }
    _sign_payload(payload, sign_key)
    return _do_post(webhook_url, payload)


def send_interactive_card(
    webhook_url: str, card: Dict[str, Any], sign_key: Optional[str] = None
) -> bool:
    """发送消息卡片到飞书"""
    payload = {
        "msg_type": "interactive",
        "card": card,
    }
    _sign_payload(payload, sign_key)
    return _do_post(webhook_url, payload)


def _do_post(url: str, payload: dict) -> bool:
    """执行 HTTP POST 请求"""
    try:
        data = json.dumps(payload).encode("utf-8")
        req = Request(url, data=data, method="POST")
        req.add_header("Content-Type", "application/json")
        with urlopen(req, timeout=15) as resp:
            result = json.loads(resp.read().decode("utf-8"))
            if result.get("code") == 0:
                logger.info("飞书消息发送成功")
                return True
            else:
                logger.warning("飞书消息发送失败: %s", result.get("msg", "未知错误"))
                return False
    except URLError as e:
        logger.error("飞书请求失败: %s", e)
        return False
    except Exception as e:
        logger.error("飞书发送异常: %s", e)
        return False


def get_decision_color(decision: str) -> str:
    """根据决策结果返回飞书卡片颜色"""
    color_map = {
        "建议进入": "green",
        "观望": "yellow",
        "不建议进入": "red",
    }
    return color_map.get(decision, "blue")


def build_result_card(state: Dict[str, Any]) -> Dict[str, Any]:
    """
    将决策分析结果构建为飞书消息卡片
    遵循飞书消息卡片格式：https://open.feishu.cn/document/uAjLw4CM/ukzMukzMukzM/feishu-cards/card-components
    """
    keyword = state.get("keyword", "N/A")
    final_score = state.get("final_score", 0)
    final_decision = state.get("final_decision", "未知")
    color = get_decision_color(final_decision)

    # ---------- header ----------
    header = {
        "title": {"tag": "plain_text", "content": f"🎯 选品决策报告：{keyword}"},
        "template": color,
    }

    elements: List[Dict[str, Any]] = []

    # ---------- 综合评分 ----------
    elements.append({
        "tag": "div",
        "fields": [
            {"is_short": True, "text": {"tag": "lark_md", "content": f"**📊 综合评分**\n{final_score}/100"}},
            {"is_short": True, "text": {"tag": "lark_md", "content": f"**🎯 最终决策**\n{final_decision}"}},
        ],
    })

    # ---------- 市场洞察 ----------
    market_score = state.get("market_score", 0)
    market_decision = state.get("market_decision", "")
    opportunities = state.get("market_opportunities", [])
    risks = state.get("market_risks", [])

    market_fields = [
        {"is_short": True, "text": {"tag": "lark_md", "content": f"**📈 市场评分**\n{market_score}/100"}},
        {"is_short": True, "text": {"tag": "lark_md", "content": f"**✅ 市场决策**\n{market_decision}"}},
    ]
    if opportunities:
        opp_text = "\n".join([f"• {o}" for o in opportunities[:3]])
        market_fields.append({
            "is_short": False,
            "text": {"tag": "lark_md", "content": f"**💡 机会点**\n{opp_text}"},
        })
    if risks:
        risk_text = "\n".join([f"• {r}" for r in risks[:3]])
        market_fields.append({
            "is_short": False,
            "text": {"tag": "lark_md", "content": f"**⚠️ 风险点**\n{risk_text}"},
        })

    elements.append({
        "tag": "div",
        "fields": market_fields,
    })
    elements.append({"tag": "hr"})

    # ---------- 产品规格与定价 ----------
    recommended_spec = state.get("recommended_spec", {})
    recommended_price = state.get("recommended_price", 0)
    differentiation = state.get("differentiation", [])

    spec_text = "\n".join([f"• {k}: {v}" for k, v in recommended_spec.items()]) if recommended_spec else "无"
    diff_text = "\n".join([f"• {d}" for d in differentiation[:4]]) if differentiation else "无"

    elements.append({
        "tag": "div",
        "fields": [
            {"is_short": True, "text": {"tag": "lark_md", "content": f"**📦 推荐规格**\n{spec_text}"}},
            {"is_short": True, "text": {"tag": "lark_md", "content": f"**💰 建议售价**\n${recommended_price}"}},
        ],
    })
    elements.append({
        "tag": "div",
        "fields": [
            {"is_short": False, "text": {"tag": "lark_md", "content": f"**🎨 差异化卖点**\n{diff_text}"}},
        ],
    })
    elements.append({"tag": "hr"})

    # ---------- 利润测算 ----------
    procurement_cost = state.get("procurement_cost", 0)
    unit_margin = state.get("unit_margin", 0)
    profit_decision = state.get("profit_decision", "")
    profit_scenarios = state.get("profit_scenarios", {})

    neutral = profit_scenarios.get("neutral", {})
    neutral_margin = neutral.get("gross_margin", unit_margin)

    elements.append({
        "tag": "div",
        "fields": [
            {"is_short": True, "text": {"tag": "lark_md", "content": f"**🏭 采购成本**\n¥{procurement_cost}/件"}},
            {"is_short": True, "text": {"tag": "lark_md", "content": f"**📈 中性毛利率**\n{neutral_margin*100:.1f}%"}},
        ],
    })
    elements.append({
        "tag": "div",
        "fields": [
            {"is_short": True, "text": {"tag": "lark_md", "content": f"**✅ 利润决策**\n{profit_decision}"}},
        ],
    })
    elements.append({"tag": "hr"})

    # ---------- 风险扫描 ----------
    risk_level = state.get("risk_level", "")
    risk_items = state.get("risk_items", [])

    risk_text_parts = []
    for r in risk_items[:5]:
        sev_icon = {"high": "🔴", "medium": "🟡", "low": "ℹ️", "critical": "❌"}.get(r.get("severity", ""), "•")
        risk_text_parts.append(f"{sev_icon} [{r['type']}] {r['detail']}")

    elements.append({
        "tag": "div",
        "fields": [
            {"is_short": True, "text": {"tag": "lark_md", "content": f"**⚠️ 风险等级**\n{risk_level}"}},
            {"is_short": True, "text": {"tag": "lark_md", "content": f"**📋 风险项数**\n{len(risk_items)}项"}},
        ],
    })
    if risk_text_parts:
        elements.append({
            "tag": "div",
            "fields": [
                {"is_short": False, "text": {"tag": "lark_md", "content": "\n".join(risk_text_parts)}},
            ],
        })
    elements.append({"tag": "hr"})

    # ---------- 供应链 ----------
    selected_supplier = state.get("selected_supplier", {})
    if selected_supplier:
        supplier_name = selected_supplier.get("name", "N/A")
        supplier_score = selected_supplier.get("score", 0)
        supplier_price = selected_supplier.get("price", 0)
        supplier_moq = selected_supplier.get("moq", 0)

        elements.append({
            "tag": "div",
            "fields": [
                {"is_short": True, "text": {"tag": "lark_md", "content": f"**🏭 供应商**\n{supplier_name}"}},
                {"is_short": True, "text": {"tag": "lark_md", "content": f"**⭐ 评分**\n{supplier_score}/100"}},
            ],
        })
        elements.append({
            "tag": "div",
            "fields": [
                {"is_short": True, "text": {"tag": "lark_md", "content": f"**💵 单价**\n¥{supplier_price}"}},
                {"is_short": True, "text": {"tag": "lark_md", "content": f"**📦 MOQ**\n{supplier_moq}件"}},
            ],
        })
        elements.append({"tag": "hr"})

    # ---------- 行动清单 ----------
    action_items = state.get("action_items", [])
    action_text = "\n".join([f"{i+1}. {item}" for i, item in enumerate(action_items)]) if action_items else "无"
    elements.append({
        "tag": "div",
        "fields": [
            {"is_short": False, "text": {"tag": "lark_md", "content": f"**📋 行动清单 ({len(action_items)}项)**\n{action_text}"}},
        ],
    })

    # ---------- 注脚 ----------
    elements.append({
        "tag": "note",
        "elements": [{"tag": "plain_text", "content": "🤖 由跨境电商选品决策系统自动生成"}],
    })

    return {"header": header, "elements": elements}


def send_decision_report(
    webhook_url: str, state: Dict[str, Any], sign_key: Optional[str] = None
) -> bool:
    """
    发送完整的选品决策报告到飞书

    Args:
        webhook_url: 飞书自定义机器人 Webhook URL
        state: 决策分析结果状态
        sign_key: 飞书自定义机器人签名校验密钥（可选）

    Returns:
        是否发送成功
    """
    card = build_result_card(state)
    return send_interactive_card(webhook_url, card, sign_key)


def send_simple_notification(
    webhook_url: str, keyword: str, score: int, decision: str, sign_key: Optional[str] = None
) -> bool:
    """
    发送简化的决策通知到飞书

    Args:
        webhook_url: 飞书自定义机器人 Webhook URL
        keyword: 产品关键词
        score: 综合评分
        decision: 最终决策
        sign_key: 飞书自定义机器人签名校验密钥（可选）
    """
    emoji_map = {"建议进入": "✅", "观望": "⚠️", "不建议进入": "❌"}
    emoji = emoji_map.get(decision, "📋")
    text = (
        f"{emoji} 选品决策完成\n"
        f"📦 产品: {keyword}\n"
        f"📊 评分: {score}/100\n"
        f"🎯 决策: {decision}"
    )
    return send_text(webhook_url, text, sign_key)
