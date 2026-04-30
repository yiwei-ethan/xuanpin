"""
共享测试夹具和状态工厂
集中管理 Mock 数据和 ProductDecisionState 创建逻辑
"""

from typing import Any, Dict, List, Optional


# ==================== 公共 Mock 数据 ====================

BASE_PRICE_DISTRIBUTION: Dict[str, float] = {
    "$0-15": 0.2,
    "$15-25": 0.55,
    "$25-35": 0.2,
    "$35+": 0.05,
}

BASE_MARKET_METRICS: Dict[str, Any] = {
    "monthly_sales": 35000,
    "top3_concentration": 0.52,
    "new_product_rate": 0.12,
    "price_distribution": dict(BASE_PRICE_DISTRIBUTION),
    "brand_count": 8,
}

BASE_RECOMMENDED_SPEC: Dict[str, str] = {
    "厚度": "12mm",
    "尺寸": "80x180cm",
    "颜色": "深蓝色+灰色",
    "材质": "TPE环保材料",
}

FINAL_DECISION_RECOMMENDED_SPEC: Dict[str, str] = {
    "thickness": "12mm",
    "size": "80x180cm",
    "color": "深蓝色+灰色",
    "material": "TPE环保材料",
}

BASE_SUPPLIER: Dict[str, Any] = {
    "name": "XX运动用品厂",
    "rating": 4.7,
    "years_in_business": 7,
    "moq": 500,
    "unit_price_cny": 16.5,
    "lead_time_days": 15,
    "certifications": ["ISO9001", "BSCI"],
}


# ==================== 状态工厂 ====================

def create_base_state(**overrides) -> Dict[str, Any]:
    """
    创建最小 ProductDecisionState，所有字段用默认值填充。
    传入的 overrides 会覆盖对应字段。
    """
    state: Dict[str, Any] = {
        "keyword": "yoga mat",
        "market_metrics": dict(BASE_MARKET_METRICS),
        "market_score": 0,
        "market_decision": "",
        "market_opportunities": [],
        "market_risks": [],
        "pain_points": {},
        "spec_gap": {},
        "recommended_spec": {},
        "recommended_price": 0.0,
        "differentiation": [],
        "procurement_cost": 0.0,
        "head_freight": 0.0,
        "profit_scenarios": {},
        "unit_margin": 0.0,
        "profit_decision": "",
        "risk_level": "",
        "risk_items": [],
        "avoidance_plan": {},
        "supplier_list": [],
        "selected_supplier": {},
        "final_score": 0,
        "final_decision": "",
        "action_items": [],
    }
    state.update(overrides)
    return state


def create_market_insight_state(keyword: str = "yoga mat") -> Dict[str, Any]:
    """创建市场洞察测试用的初始状态（只有 keyword 不同）。"""
    return create_base_state(keyword=keyword)


def create_product_mining_state(keyword: str = "yoga mat") -> Dict[str, Any]:
    """创建产品挖掘测试用的初始状态（含市场洞察输出）。"""
    return create_base_state(
        keyword=keyword,
        market_score=70,
        market_decision="通过",
        market_opportunities=["市场有机会"],
        market_risks=["竞争激烈"],
    )


def create_profit_calculation_state(recommended_price: float = 29.99) -> Dict[str, Any]:
    """创建利润测算测试用的初始状态（含产品挖掘输出）。"""
    return create_base_state(
        market_score=70,
        market_decision="通过",
        market_opportunities=["市场有机会"],
        market_risks=["竞争激烈"],
        pain_points={"厚度不够": 0.62},
        spec_gap={"12mm": 0.08},
        recommended_spec=dict(BASE_RECOMMENDED_SPEC),
        recommended_price=recommended_price,
        differentiation=["12mm超厚设计"],
    )


def create_risk_assessment_state(
    keyword: str = "yoga mat",
    recommended_spec: Optional[Dict[str, str]] = None,
) -> Dict[str, Any]:
    """创建风险扫描测试用的初始状态（含利润测算输出）。"""
    return create_base_state(
        keyword=keyword,
        market_score=70,
        market_decision="通过",
        market_opportunities=["市场有机会"],
        market_risks=["竞争激烈"],
        pain_points={"厚度不够": 0.62},
        spec_gap={"12mm": 0.08},
        recommended_spec=recommended_spec or dict(BASE_RECOMMENDED_SPEC),
        recommended_price=29.99,
        differentiation=["12mm超厚设计"],
        procurement_cost=16.5,
        head_freight=1.20,
        profit_scenarios={
            "conservative": {"gross_margin": 0.18, "net_profit": 6.5, "roi": 0.22},
            "neutral": {"gross_margin": 0.28, "net_profit": 10.2, "roi": 0.35},
            "optimistic": {"gross_margin": 0.38, "net_profit": 14.8, "roi": 0.48},
        },
        unit_margin=0.28,
        profit_decision="通过",
    )


def create_supplier_matching_state(
    keyword: str = "yoga mat",
    recommended_spec: Optional[Dict[str, str]] = None,
) -> Dict[str, Any]:
    """创建供应链匹配测试用的初始状态（含风险扫描输出）。"""
    return create_base_state(
        keyword=keyword,
        market_score=70,
        market_decision="通过",
        market_opportunities=["市场有机会"],
        market_risks=["竞争激烈"],
        pain_points={"厚度不够": 0.62},
        spec_gap={"12mm": 0.08},
        recommended_spec=recommended_spec or dict(BASE_RECOMMENDED_SPEC),
        recommended_price=29.99,
        differentiation=["12mm超厚设计"],
        procurement_cost=16.5,
        head_freight=1.20,
        profit_scenarios={"neutral": {"gross_margin": 0.28}},
        unit_margin=0.28,
        profit_decision="通过",
        risk_level="中危",
    )


def create_final_decision_high_state() -> Dict[str, Any]:
    """
    创建"建议进入"场景的状态。
    market=85, margin=0.40, 低危, 供应商评分 85 → 加权得分 ~83 → 建议进入。
    """
    supplier = dict(BASE_SUPPLIER)
    supplier["score"] = 85
    return create_base_state(
        market_score=85,
        market_decision="通过",
        market_opportunities=["高端市场缺口大"],
        market_risks=["品牌认知需建立"],
        pain_points={"厚度不够": 0.62},
        spec_gap={"12mm": 0.08},
        recommended_spec=dict(FINAL_DECISION_RECOMMENDED_SPEC),
        recommended_price=39.99,
        differentiation=["15mm超厚设计", "无味环保材料", "双面防滑纹理", "SGS认证"],
        procurement_cost=16.5,
        head_freight=1.20,
        profit_scenarios={"neutral": {"gross_margin": 0.40}},
        unit_margin=0.40,
        profit_decision="通过",
        risk_level="低危",
        risk_items=[],
        avoidance_plan={},
        supplier_list=[supplier],
        selected_supplier=supplier,
        final_score=0,
        final_decision="",
        action_items=[],
    )


def create_final_decision_medium_state() -> Dict[str, Any]:
    """
    创建"观望"场景的状态。
    market=65, margin=0.25, 中危, 供应商评分 70 → 加权得分 ~62 → 观望。
    """
    supplier = dict(BASE_SUPPLIER)
    supplier["score"] = 70
    return create_base_state(
        market_score=65,
        market_decision="通过",
        market_opportunities=["市场有机会"],
        market_risks=["竞争激烈"],
        pain_points={"厚度不够": 0.62},
        spec_gap={"12mm": 0.08},
        recommended_spec=dict(BASE_RECOMMENDED_SPEC),
        recommended_price=29.99,
        differentiation=["12mm超厚设计", "无味环保材料", "赠送收纳带"],
        procurement_cost=16.5,
        head_freight=1.20,
        profit_scenarios={"neutral": {"gross_margin": 0.25}},
        unit_margin=0.25,
        profit_decision="通过",
        risk_level="中危",
        risk_items=[
            {"type": "专利风险", "detail": "外观专利风险", "severity": "medium"},
        ],
        avoidance_plan={
            "专利规避": "修改设计规避专利风险",
            "认证准备": "准备相关认证",
        },
        supplier_list=[supplier],
        selected_supplier=supplier,
        final_score=0,
        final_decision="",
        action_items=[],
    )


def create_final_decision_low_state() -> Dict[str, Any]:
    """
    创建"不建议进入"场景的状态。
    market=50, margin=0.15, 高危, 供应商评分 50 → 加权得分 ~41 → 不建议进入。
    """
    supplier = dict(BASE_SUPPLIER)
    supplier["score"] = 50
    return create_base_state(
        market_score=50,
        market_decision="拒绝",
        market_opportunities=[],
        market_risks=["市场饱和", "竞争激烈"],
        pain_points={"厚度不够": 0.62},
        spec_gap={"12mm": 0.08},
        recommended_spec=dict(BASE_RECOMMENDED_SPEC),
        recommended_price=19.99,
        differentiation=["12mm超厚设计"],
        procurement_cost=16.5,
        head_freight=1.20,
        profit_scenarios={"neutral": {"gross_margin": 0.15}},
        unit_margin=0.15,
        profit_decision="边缘",
        risk_level="高危",
        risk_items=[
            {"type": "专利风险", "detail": "外观专利风险", "severity": "high"},
            {"type": "竞争风险", "detail": "头部集中度80%", "severity": "high"},
        ],
        avoidance_plan={},
        supplier_list=[supplier],
        selected_supplier=supplier,
        final_score=0,
        final_decision="",
        action_items=[],
    )
