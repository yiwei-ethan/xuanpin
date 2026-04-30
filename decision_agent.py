"""
跨境电商选品决策 Agent
基于 LangGraph 构建的六步决策工作流
"""

from typing import TypedDict, List, Dict, Optional, Any
from langgraph.graph import StateGraph, END
from config_manager import get_config


# ==================== 状态定义 ====================

class ProductDecisionState(TypedDict):
    """
    跨境电商选品决策 Agent 的完整状态定义
    
    包含从市场洞察到最终决策的六个步骤的所有数据
    """
    
    # ========== 输入 ==========
    keyword: str  # 用户输入的产品关键词
    
    # ========== 第一步：市场洞察的输出 ==========
    market_metrics: Dict[str, Any]  # 市场指标
    # 包含：
    # - monthly_sales: float (总月销量)
    # - top3_concentration: float (头部集中度 0-1)
    # - new_product_rate: float (新品渗透率 0-1)
    # - price_distribution: Dict[str, float] (价格带分布)
    
    market_score: int  # 市场评分 0-100
    market_decision: str  # 市场决策：通过/拒绝
    market_opportunities: List[str]  # 机会点列表
    market_risks: List[str]  # 风险点列表
    
    # ========== 第二步：产品挖掘的输出 ==========
    pain_points: Dict[str, float]  # 差评痛点及占比，如 {"厚度不够": 0.62}
    spec_gap: Dict[str, Any]  # 规格缺口分析
    recommended_spec: Dict[str, Any]  # 推荐规格（厚度、尺寸、颜色等）
    recommended_price: float  # 建议售价（美元）
    differentiation: List[str]  # 差异化卖点列表
    
    # ========== 第三步：利润测算的输出 ==========
    procurement_cost: float  # 采购价（人民币）
    head_freight: float  # 头程运费（美元）
    profit_scenarios: Dict[str, Dict[str, Any]]  # 三档场景利润测算
    # 结构：
    # {
    #     "conservative": {"gross_margin": 0.15, "net_profit": 5.2},
    #     "neutral": {"gross_margin": 0.25, "net_profit": 8.5},
    #     "optimistic": {"gross_margin": 0.35, "net_profit": 12.8}
    # }
    unit_margin: float  # 中性场景毛利率（0-1）
    profit_decision: str  # 利润决策：通过/边缘/拒绝
    
    # ========== 第四步：风险扫描的输出 ==========
    risk_level: str  # 风险等级：高危/中危/低危
    risk_items: List[Dict[str, str]]  # 风险项列表
    # 每项结构：{"type": "专利风险", "detail": "发现3个相关专利..."}
    avoidance_plan: Dict[str, Any]  # 规避方案
    
    # ========== 第五步：供应链匹配的输出 ==========
    supplier_list: List[Dict[str, Any]]  # 供应商列表
    # 每项结构：{"name": "...", "rating": 4.5, "moq": 100, "price": 15.5}
    selected_supplier: Dict[str, Any]  # 选中的供应商信息
    
    # ========== 第六步：决策输出的输出 ==========
    final_score: int  # 综合评分 0-100
    final_decision: str  # 最终决策：建议进入/不建议进入/观望
    action_items: List[str]  # 行动清单


# ==================== 评分辅助函数 ====================

def _score_by_min_threshold(value: float, thresholds: list) -> int:
    """按阈值列表（min 匹配）计算分数，从高到低匹配第一个满足 min 的档位"""
    for t in sorted(thresholds, key=lambda x: x.get("min", 0), reverse=True):
        if value >= t.get("min", 0):
            return t["score"]
    return thresholds[-1]["score"] if thresholds else 0


def _score_by_max_threshold(value: float, thresholds: list) -> int:
    """按阈值列表（max 匹配）计算分数，从低到高匹配第一个满足 max 的档位"""
    for t in sorted(thresholds, key=lambda x: x.get("max", 1)):
        if value <= t.get("max", 1):
            return t["score"]
    return thresholds[-1]["score"] if thresholds else 0


# ==================== 节点函数（占位符，后续实现） ====================

def market_insight_node(state: ProductDecisionState) -> ProductDecisionState:
    """
    第一步：市场洞察
    
    分析目标市场的整体情况，包括：
    - 市场规模和增长趋势
    - 竞争格局和集中度
    - 新品表现和机会点
    - 价格带分布
    
    Args:
        state: 当前状态，包含keyword
        
    Returns:
        更新后的状态，包含市场分析结果
    """
    print(f"📊 [Step 1] 正在分析市场: {state['keyword']}")
    
    # ==================== 1. 生成模拟市场数据 ====================
    # 在实际应用中，这里应该调用真实的市场数据API
    mock = get_config("market_insight", {}).get("mock_data", {})
    monthly_sales = mock.get("monthly_sales", 35000)
    top3_concentration = mock.get("top3_concentration", 0.52)
    new_product_rate = mock.get("new_product_rate", 0.12)
    price_distribution = mock.get("price_distribution", {
        "$0-15": 0.2, "$15-25": 0.55, "$25-35": 0.2, "$35+": 0.05
    })
    brand_count = mock.get("brand_count", 8)
    
    # 保存市场指标
    state['market_metrics'] = {
        'monthly_sales': monthly_sales,
        'top3_concentration': top3_concentration,
        'new_product_rate': new_product_rate,
        'price_distribution': price_distribution,
        'brand_count': brand_count
    }
    
    # ==================== 2. 计算市场评分 ====================
    market_score = 0

    # 2.1 月销量评分
    ms_cfg = get_config("market_insight.scoring.monthly_sales")
    sales_score = _score_by_min_threshold(monthly_sales, ms_cfg["thresholds"])
    market_score += sales_score

    # 2.2 头部集中度评分
    tc_cfg = get_config("market_insight.scoring.top3_concentration")
    concentration_score = _score_by_max_threshold(top3_concentration, tc_cfg["thresholds"])
    market_score += concentration_score

    # 2.3 新品渗透率评分
    np_cfg = get_config("market_insight.scoring.new_product_rate")
    new_product_score = _score_by_min_threshold(new_product_rate, np_cfg["thresholds"])
    market_score += new_product_score

    # 2.4 品牌数量评分
    bc_cfg = get_config("market_insight.scoring.brand_count")
    brand_score = _score_by_min_threshold(brand_count, bc_cfg["thresholds"])
    market_score += brand_score

    state['market_score'] = market_score

    # ==================== 3. 判断决策 ====================
    passing_score = get_config("market_insight.passing_score")
    if market_score >= passing_score:
        state['market_decision'] = '通过'
    else:
        state['market_decision'] = '拒绝'
        # 如果拒绝，生成相应的机会点和风险点
        state['market_opportunities'] = []
        state['market_risks'] = ['市场条件不成熟，建议重新选择品类']

        print(f"❌ 市场评分: {market_score}/100 - 未通过（低于{passing_score}分）")
        print(f"   月销量得分: {sales_score}/{ms_cfg['max_score']}")
        print(f"   集中度得分: {concentration_score}/{tc_cfg['max_score']}")
        print(f"   新品率得分: {new_product_score}/{np_cfg['max_score']}")
        print(f"   品牌数得分: {brand_score}/{bc_cfg['max_score']}")

        return state
    
    # ==================== 4. 生成机会点和风险点 ====================
    analysis = get_config("market_insight.analysis")
    fallback = get_config("market_insight.fallback_messages")
    opportunities = []
    risks = []

    # 4.1 分析价格带机会
    pb = analysis["price_band"]
    share_25_35 = price_distribution.get("$25-35", 0)
    if share_25_35 < pb["mid_high_opportunity"]["max_share"]:
        opportunities.append(pb["mid_high_opportunity"]["message"])

    share_35 = price_distribution.get("$35+", 0)
    if share_35 < pb["high_end_opportunity"]["max_share"]:
        opportunities.append(pb["high_end_opportunity"]["message"])

    share_15_25 = price_distribution.get("$15-25", 0)
    if share_15_25 > pb["mainstream_opportunity"]["min_share"]:
        opportunities.append(pb["mainstream_opportunity"]["message"])

    # 4.2 分析竞争格局
    comp = analysis["competition"]
    if top3_concentration > comp["high_concentration_risk"]["min_concentration"]:
        risks.append(comp["high_concentration_risk"]["message"].format(pct=top3_concentration * 100))
    elif top3_concentration < comp["low_concentration_opportunity"]["max_concentration"]:
        opportunities.append(comp["low_concentration_opportunity"]["message"])

    # 4.3 分析新品机会
    np_analysis = analysis["new_product"]
    if new_product_rate > np_analysis["high_rate_opportunity"]["min_rate"]:
        opportunities.append(np_analysis["high_rate_opportunity"]["message"].format(pct=new_product_rate * 100))
    elif new_product_rate < np_analysis["low_rate_risk"]["max_rate"]:
        risks.append(np_analysis["low_rate_risk"]["message"].format(pct=new_product_rate * 100))

    # 4.4 分析市场规模
    ms = analysis["market_size"]
    if monthly_sales > ms["large_opportunity"]["min_sales"]:
        opportunities.append(ms["large_opportunity"]["message"].format(sales=f"{monthly_sales:,}"))
    elif monthly_sales < ms["small_risk"]["max_sales"]:
        risks.append(ms["small_risk"]["message"].format(sales=f"{monthly_sales:,}"))

    # 4.5 其他通用机会和风险
    bc = analysis["brand_count"]
    if brand_count > bc["many_brands_risk"]["min_count"]:
        risks.append(bc["many_brands_risk"]["message"].format(count=brand_count))
    elif brand_count < bc["few_brands_opportunity"]["max_count"]:
        opportunities.append(bc["few_brands_opportunity"]["message"].format(count=brand_count))

    # 确保至少有一个机会点和一个风险点
    if not opportunities:
        opportunities.append(fallback["default_opportunity"])

    if not risks:
        risks.append(fallback["default_risk"])
    
    state['market_opportunities'] = opportunities
    state['market_risks'] = risks
    
    # ==================== 5. 输出详细分析结果 ====================
    print(f"✅ 市场评分: {market_score}/100 - 通过")
    print(f"   📈 月销量: {monthly_sales:,} (得分: {sales_score}/30)")
    print(f"   🎯 头部集中度: {top3_concentration*100:.0f}% (得分: {concentration_score}/25)")
    print(f"   🆕 新品渗透率: {new_product_rate*100:.0f}% (得分: {new_product_score}/25)")
    print(f"   🏷️  品牌数量: {brand_count}个 (得分: {brand_score}/20)")
    print(f"\n   💡 机会点 ({len(opportunities)}个):")
    for opp in opportunities:
        print(f"      {opp}")
    print(f"\n   ⚠️  风险点 ({len(risks)}个):")
    for risk in risks:
        print(f"      {risk}")
    
    return state


def product_mining_node(state: ProductDecisionState) -> ProductDecisionState:
    """
    第二步：产品挖掘
    
    深入分析用户需求，找出产品改进机会：
    - 差评痛点分析
    - 规格缺口识别
    - 推荐产品规格
    - 差异化卖点提炼
    
    Args:
        state: 当前状态，包含keyword和市场分析结果
        
    Returns:
        更新后的状态，包含产品挖掘结果
    """
    print(f"\n🔍 [Step 2] 正在挖掘产品机会: {state['keyword']}")
    
    # ==================== 1. 模拟差评分析 ====================
    # 在实际应用中，这里应该调用评论爬虫和NLP分析API
    pain_points = get_config("product_mining.mock_pain_points", {})
    
    state['pain_points'] = pain_points
    
    print(f"\n   📊 差评痛点分析:")
    for pain, ratio in sorted(pain_points.items(), key=lambda x: x[1], reverse=True):
        bar = "█" * int(ratio * 30)
        print(f"      {pain}: {ratio*100:.0f}% {bar}")
    
    # ==================== 2. 模拟规格分析 ====================
    # 统计各规格的销量占比
    spec_gap = get_config("product_mining.mock_spec_gap", {})
    
    state['spec_gap'] = spec_gap
    
    print(f"\n   📏 规格分布分析:")
    for spec, ratio in sorted(spec_gap.items(), key=lambda x: float(x[0].replace('mm', ''))):
        bar = "█" * int(ratio * 30)
        print(f"      {spec}: {ratio*100:.0f}% {bar}")
    
    # ==================== 3. 识别规格缺口 ====================
    # 核心逻辑：找到"高痛点 + 低市场份额"的规格
    print(f"\n   🔎 规格缺口识别:")
    
    # 提取主要痛点
    major_pain_threshold = get_config("product_mining.major_pain_threshold", 0.50)
    major_pains = {k: v for k, v in pain_points.items() if v > major_pain_threshold}
    
    if not major_pains:
        print("      ⚠️  未发现显著的主要痛点（>50%）")
        major_pains = {"无明显痛点": 0.3}
    
    # 分析厚度相关的痛点
    thickness_pain_ratio = pain_points.get("厚度不够", 0)
    
    # 找到市场份额较低但可能解决痛点的规格
    low_share_threshold = get_config("product_mining.low_share_threshold", 0.10)
    low_share_specs = {k: v for k, v in spec_gap.items() if v < low_share_threshold}
    
    if low_share_specs:
        # 选择市场份额最低但有潜力的规格
        recommended_thickness = max(low_share_specs.keys(), key=lambda x: float(x.replace('mm', '')))
        print(f"      ✅ 发现规格缺口: {recommended_thickness} 厚度")
        print(f"         - 市场份额仅: {low_share_specs[recommended_thickness]*100:.0f}%")
        print(f"         - 但'{list(major_pains.keys())[0]}'痛点占比: {thickness_pain_ratio*100:.0f}%")
    else:
        # 如果没有明显缺口，选择主流规格
        recommended_thickness = max(spec_gap.keys(), key=lambda x: float(x.replace('mm', '')))
        print(f"      ℹ️  无明显规格缺口，选择主流规格: {recommended_thickness}")
    
    # ==================== 4. 生成推荐规格 ====================
    # 基于痛点和规格缺口，生成完整的产品规格建议
    default_spec = get_config("product_mining.default_spec", {})
    recommended_spec = {
        "厚度": recommended_thickness,
        "尺寸": default_spec.get("尺寸", "80x180cm"),
        "颜色": default_spec.get("颜色", "深蓝色+灰色"),
        "材质": default_spec.get("材质", "TPE环保材料"),
        "纹理": default_spec.get("纹理", "双面防滑纹理")
    }
    
    state['recommended_spec'] = recommended_spec
    
    print(f"\n   ✨ 推荐产品规格:")
    for key, value in recommended_spec.items():
        print(f"      • {key}: {value}")
    
    # ==================== 5. 生成建议售价 ====================
    # 基于价格带分布，避开红海区间，选择有利润空间的价位
    price_distribution = state['market_metrics'].get('price_distribution', {})
    pricing_cfg = get_config("product_mining.pricing")

    # 策略：选择竞争较少但有需求的价格区间
    mid_high = pricing_cfg["mid_high_strategy"]
    high_end = pricing_cfg["high_end_strategy"]
    default_pricing = pricing_cfg["default_strategy"]

    if price_distribution.get(mid_high["price_band"], 0) < mid_high["max_share"]:
        recommended_price = mid_high["price"]
        pricing_strategy = mid_high["note"]
    elif price_distribution.get(high_end["price_band"], 0) < high_end["max_share"]:
        recommended_price = high_end["price"]
        pricing_strategy = high_end["note"]
    else:
        recommended_price = default_pricing["price"]
        pricing_strategy = default_pricing["note"]
    
    state['recommended_price'] = recommended_price
    
    print(f"\n   💰 建议售价: ${recommended_price}")
    print(f"      策略: {pricing_strategy}")
    
    # ==================== 6. 生成差异化卖点 ====================
    differentiation = []

    # 6.1 基于主要痛点生成核心卖点
    top_pain = max(pain_points.items(), key=lambda x: x[1])
    if top_pain[0] == "厚度不够":
        differentiation.append(f"{recommended_thickness}超厚设计（解决'{top_pain[0]}'痛点，{top_pain[1]*100:.0f}%用户关注）")
    elif top_pain[0] == "容易卷边":
        differentiation.append("加厚防卷边设计（解决'{0}'痛点，{1:.0f}%用户关注）".format(top_pain[0], top_pain[1]*100))

    # 6.2 基于次要痛点生成附加卖点
    second_pain = sorted(pain_points.items(), key=lambda x: x[1], reverse=True)[1]
    if second_pain[0] == "有异味":
        differentiation.append("无味环保TPE材料（解决'{0}'痛点，{1:.0f}%用户关注）".format(second_pain[0], second_pain[1]*100))
    elif second_pain[0] == "防滑差":
        differentiation.append("双面防滑纹理设计（解决'{0}'痛点，{1:.0f}%用户关注）".format(second_pain[0], second_pain[1]*100))

    # 6.3-6.4 从配置中读取附加卖点
    for extra in get_config("product_mining.extra_selling_points", []):
        differentiation.append(extra)
    
    state['differentiation'] = differentiation
    
    print(f"\n   🎯 差异化卖点 ({len(differentiation)}个):")
    for i, diff in enumerate(differentiation, 1):
        print(f"      {i}. {diff}")
    
    # ==================== 7. 检查是否有足够的差异化机会 ====================
    # 如果找不到任何有效的差异化点，应该终止流程
    min_diff = get_config("product_mining.min_differentiation_count", 2)
    if len(differentiation) < min_diff:
        print(f"\n   ❌ 警告: 差异化卖点不足（仅{len(differentiation)}个），难以形成竞争优势")
        print(f"      建议: 重新选择关键词或调整产品方向")
        
        # 设置标志让后续节点知道应该终止
        state['final_decision'] = '不建议进入'
        state['final_score'] = 40
        state['action_items'] = ['产品差异化机会不足，难以在竞争中脱颖而出']
        
        return state
    
    # ==================== 8. 输出总结 ====================
    print(f"\n   ✅ 产品挖掘完成")
    print(f"      主要痛点: {list(pain_points.keys())[0]} ({pain_points[list(pain_points.keys())[0]]*100:.0f}%)")
    print(f"      推荐规格: {recommended_thickness}")
    print(f"      建议售价: ${recommended_price}")
    print(f"      差异化卖点: {len(differentiation)}个")
    
    return state


def profit_calculation_node(state: ProductDecisionState) -> ProductDecisionState:
    """
    第三步：利润测算
    
    计算不同场景下的利润情况：
    - 采购成本
    - 物流成本
    - 平台费用
    - 三档利润场景（保守/中性/乐观）
    
    Args:
        state: 当前状态，包含recommended_price和recommended_spec
        
    Returns:
        更新后的状态，包含利润测算结果
    """
    print(f"\n💰 [Step 3] 正在测算利润...")
    
    # ==================== 1. 获取输入参数 ====================
    recommended_price = state['recommended_price']
    recommended_spec = state['recommended_spec']
    
    print(f"\n   📦 产品规格: {recommended_spec.get('厚度', 'N/A')}")
    print(f"   💵 建议售价: ${recommended_price}")
    
    # ==================== 2. 模拟采购成本 ====================
    # 在实际应用中，这里应该调用1688 API或供应商数据库
    mock_costs = get_config("profit_calculation.mock_costs", {})
    procurement_cost_cny = mock_costs.get("procurement_cost_cny", 16.5)
    head_freight_usd = mock_costs.get("head_freight_usd", 1.20)

    state['procurement_cost'] = procurement_cost_cny
    state['head_freight'] = head_freight_usd

    # 汇率
    exchange_rate = get_config("general.exchange_rate", 7.3)

    # 转换采购成本为美元
    procurement_cost_usd = procurement_cost_cny / exchange_rate
    
    print(f"\n   🏭 采购成本: ¥{procurement_cost_cny} (${procurement_cost_usd:.2f})")
    print(f"   🚢 头程运费: ${head_freight_usd:.2f}/件 (海运)")
    
    # ==================== 3. 定义三档场景参数 ====================
    scenarios_config = get_config("profit_calculation.scenarios", {})
    
    # ==================== 4. 计算各场景利润 ====================
    profit_scenarios = {}
    
    for scenario_key, config in scenarios_config.items():
        # 计算净售价（考虑折扣）
        net_price = recommended_price * (1 - config['discount_rate'])

        # 计算各项成本
        commission_rate = get_config("profit_calculation.commission_rate", 0.15)
        commission = net_price * commission_rate
        fba_fee = get_config("profit_calculation.fba_fee", 4.75)
        advertising = net_price * config['ad_ratio']
        return_cost = net_price * config['return_rate']  # 退货成本
        
        # 总成本
        total_cost = (
            procurement_cost_usd + 
            head_freight_usd + 
            commission + 
            fba_fee + 
            advertising + 
            return_cost
        )
        
        # 毛利和毛利率
        gross_profit = net_price - total_cost
        gross_margin = gross_profit / net_price if net_price > 0 else 0
        
        # ROI（投资回报率）
        investment = procurement_cost_usd + head_freight_usd
        roi = gross_profit / investment if investment > 0 else 0
        
        # 保存场景数据
        profit_scenarios[scenario_key] = {
            'gross_margin': round(gross_margin, 4),
            'net_profit': round(gross_profit, 2),
            'roi': round(roi, 4),
            'details': {
                'net_price': round(net_price, 2),
                'commission': round(commission, 2),
                'fba_fee': fba_fee,
                'advertising': round(advertising, 2),
                'return_cost': round(return_cost, 2),
                'total_cost': round(total_cost, 2),
                'ad_ratio': config['ad_ratio'],
                'return_rate': config['return_rate'],
                'discount_rate': config['discount_rate']
            }
        }
    
    state['profit_scenarios'] = profit_scenarios
    
    # 中性场景的毛利率作为主要指标
    unit_margin = profit_scenarios['neutral']['gross_margin']
    state['unit_margin'] = unit_margin
    
    # ==================== 5. 输出详细利润分析 ====================
    print(f"\n   📊 三档场景利润分析:")
    print(f"   {'='*70}")
    
    for scenario_key, scenario_data in profit_scenarios.items():
        config = scenarios_config[scenario_key]
        details = scenario_data['details']
        
        print(f"\n   🔹 {config['name']}:")
        print(f"      广告占比: {config['ad_ratio']*100:.0f}% | "
              f"退货率: {config['return_rate']*100:.0f}% | "
              f"折扣: {config['discount_rate']*100:.0f}%")
        print(f"      净售价: ${details['net_price']:.2f}")
        print(f"      成本明细:")
        print(f"         • 采购成本: ${procurement_cost_usd:.2f}")
        print(f"         • 头程运费: ${head_freight_usd:.2f}")
        print(f"         • 平台佣金: ${details['commission']:.2f} (15%)")
        print(f"         • FBA费用: ${details['fba_fee']:.2f}")
        print(f"         • 广告费用: ${details['advertising']:.2f} ({config['ad_ratio']*100:.0f}%)")
        print(f"         • 退货成本: ${details['return_cost']:.2f} ({config['return_rate']*100:.0f}%)")
        print(f"      总成本: ${details['total_cost']:.2f}")
        print(f"      ✅ 毛利润: ${scenario_data['net_profit']:.2f}")
        print(f"      📈 毛利率: {scenario_data['gross_margin']*100:.1f}%")
        print(f"      💹 ROI: {scenario_data['roi']*100:.1f}%")
    
    print(f"\n   {'='*70}")
    
    # ==================== 6. 判断决策 ====================
    profit_thresholds = get_config("profit_calculation.decision_thresholds", {})
    if unit_margin >= profit_thresholds.get("pass_threshold", 0.20):
        profit_decision = "通过"
        decision_icon = "✅"
        decision_note = "利润空间充足"
    elif unit_margin >= profit_thresholds.get("marginal_threshold", 0.15):
        profit_decision = "边缘"
        decision_icon = "⚠️"
        decision_note = "利润空间一般，需优化成本"
    else:
        profit_decision = "拒绝"
        decision_icon = "❌"
        decision_note = "利润空间不足，无法支撑运营"
    
    state['profit_decision'] = profit_decision
    
    print(f"\n   {decision_icon} 利润决策: {profit_decision}")
    print(f"      中性场景毛利率: {unit_margin*100:.1f}%")
    print(f"      {decision_note}")
    
    # ==================== 7. 盈亏平衡分析 ====================
    # 计算盈亏平衡的广告占比
    commission_rate = get_config("profit_calculation.commission_rate", 0.15)
    fixed_costs = procurement_cost_usd + head_freight_usd + (recommended_price * commission_rate) + fba_fee
    breakeven_ad_ratio = (recommended_price - fixed_costs) / recommended_price if recommended_price > 0 else 0
    
    print(f"\n   📉 盈亏平衡分析:")
    print(f"      固定成本: ${fixed_costs:.2f} (采购+运费+佣金+FBA)")
    print(f"      最大可承受广告占比: {breakeven_ad_ratio*100:.1f}%")
    print(f"      当前中性广告占比: {scenarios_config['neutral']['ad_ratio']*100:.0f}%")
    
    if breakeven_ad_ratio < scenarios_config['neutral']['ad_ratio']:
        print(f"      ⚠️  警告: 广告占比超过盈亏平衡点，存在亏损风险")
    else:
        buffer = (breakeven_ad_ratio - scenarios_config['neutral']['ad_ratio']) * 100
        print(f"      ✅ 安全边际: {buffer:.1f}%")
    
    # ==================== 8. 敏感性分析 ====================
    print(f"\n   🔍 敏感性分析（中性场景）:")
    
    # 价格变动±10%的影响
    for price_change in [-10, 0, 10]:
        test_price = recommended_price * (1 + price_change / 100)
        test_net_price = test_price * (1 - scenarios_config['neutral']['discount_rate'])
        test_commission = test_net_price * 0.15
        test_advertising = test_net_price * scenarios_config['neutral']['ad_ratio']
        test_return_cost = test_net_price * scenarios_config['neutral']['return_rate']
        test_total_cost = procurement_cost_usd + head_freight_usd + test_commission + fba_fee + test_advertising + test_return_cost
        test_profit = test_net_price - test_total_cost
        test_margin = test_profit / test_net_price if test_net_price > 0 else 0
        
        change_symbol = "↓" if price_change < 0 else ("↑" if price_change > 0 else "=")
        print(f"      售价${test_price:.2f} ({change_symbol}{abs(price_change)}%): "
              f"毛利率 {test_margin*100:.1f}% | 毛利 ${test_profit:.2f}")
    
    print(f"\n   {'='*70}")
    
    return state


def risk_assessment_node(state: ProductDecisionState) -> ProductDecisionState:
    """
    第四步：风险扫描
    
    全面扫描各类风险：
    - 商标侵权风险
    - 专利侵权风险
    - 政策合规风险
    - 供应链风险
    - 市场竞争风险
    
    Args:
        state: 当前状态，包含keyword和recommended_spec
        
    Returns:
        更新后的状态，包含风险评估结果
    """
    print(f"\n⚠️  [Step 4] 正在扫描风险: {state['keyword']}")
    
    # ==================== 1. 初始化风险列表 ====================
    risk_items = []
    avoidance_plan = {}
    
    # ==================== 2. 商标检查 ====================
    print(f"\n   🔍 [2.1] 商标检查...")
    
    keyword = state['keyword'].lower()
    
    # Mock数据：模拟已注册商标列表
    registered_trademarks = get_config("risk_assessment.registered_trademarks", [])
    
    trademark_risk = False
    for trademark in registered_trademarks:
        if trademark in keyword:
            risk_items.append({
                'type': '商标风险',
                'detail': f'关键词中包含已注册商标"{trademark}"',
                'severity': 'high',
                'action': f'避免在标题和描述中使用"{trademark}"'
            })
            trademark_risk = True
            avoidance_plan['商标规避'] = f'避免使用品牌词"{trademark}"，改用通用描述'
            print(f"      ❌ 发现商标风险: {trademark}")
    
    if not trademark_risk:
        print(f"      ✅ 无商标风险")
    
    # ==================== 3. 专利检查 ====================
    print(f"\n   🔍 [2.2] 专利检查...")
    
    # Mock数据：模拟专利数据库查询
    # 在实际应用中，这里应该调用USPTO或其他专利数据库API
    patent_configs = get_config("risk_assessment.mock_patents", [])
    patent_risks = []

    # 根据产品类型匹配相关专利
    product_type = state['keyword'].lower()
    for pc in patent_configs:
        if any(p in product_type for p in pc.get("product_patterns", [])):
            for p in pc.get("patents", []):
                patent_risks.append(p)
    
    # 评估专利风险
    patent_thresh = get_config("risk_assessment.patent_thresholds", {})
    high_risk_patents = [p for p in patent_risks if p['similarity'] >= patent_thresh.get("high_risk", 0.70)]
    medium_risk_patents = [p for p in patent_risks if patent_thresh.get("medium_risk", 0.40) <= p['similarity'] < patent_thresh.get("high_risk", 0.70)]
    
    patent_risk_found = False
    
    for patent in high_risk_patents:
        risk_items.append({
            'type': '外观专利',
            'detail': f'{patent["patent_type"]} {patent["patent_number"]}，相似度{patent["similarity"]*100:.0f}%',
            'severity': 'high',
            'action': f'修改{patent["risk_feature"]}'
        })
        patent_risk_found = True
        print(f"      ⚠️  高危专利: {patent['patent_number']} (相似度{patent['similarity']*100:.0f}%)")
    
    for patent in medium_risk_patents:
        risk_items.append({
            'type': '实用新型',
            'detail': f'{patent["patent_type"]} {patent["patent_number"]}，相似度{patent["similarity"]*100:.0f}%',
            'severity': 'medium',
            'action': f'注意{patent["risk_feature"]}的设计差异'
        })
        print(f"      ℹ️  中危专利: {patent['patent_number']} (相似度{patent['similarity']*100:.0f}%)")
    
    if not patent_risk_found and not medium_risk_patents:
        print(f"      ✅ 无专利风险")
    
    # 生成专利规避方案
    if high_risk_patents:
        avoidance_plan['专利规避'] = '将圆角边缘改为直角边缘，调整对齐线设计'
    if medium_risk_patents:
        avoidance_plan.setdefault('专利注意', '确保防滑纹理与专利设计有明显区别')
    
    # ==================== 4. 政策合规检查 ====================
    print(f"\n   🔍 [2.3] 政策合规检查...")
    
    # Mock数据：受限类目列表
    restricted_categories = get_config("risk_assessment.restricted_categories", [])
    
    # 检查是否属于受限类目
    policy_risk = False
    for category in restricted_categories:
        if category in product_type:
            risk_items.append({
                'type': '政策风险',
                'detail': f'产品属于受限类目: {category}',
                'severity': 'critical',
                'action': '需要特殊资质或禁止销售'
            })
            policy_risk = True
            avoidance_plan['政策合规'] = '申请特殊销售资质或选择其他品类'
            print(f"      ❌ 政策风险: {category}")
    
    # 检查是否需要特殊认证
    certification_required = []
    cert_configs = get_config("risk_assessment.certification_requirements", [])
    for cc in cert_configs:
        if any(p in product_type for p in cc.get("product_patterns", [])):
            certification_required = cc.get("certifications", [])
            break
    
    if certification_required:
        cert_names = ', '.join([c['name'] for c in certification_required])
        risk_items.append({
            'type': '认证要求',
            'detail': f'需要{cert_names}',
            'severity': 'low',
            'action': '提前准备认证材料'
        })
        avoidance_plan['认证准备'] = f'预留2-3周时间和$1000-1500预算用于{cert_names}'
        print(f"      ℹ️  需要认证: {cert_names}")
    
    if not policy_risk and not certification_required:
        print(f"      ✅ 无政策风险")
    
    # ==================== 5. 供应链风险评估 ====================
    print(f"\n   🔍 [2.4] 供应链风险评估...")

    # 基于产品规格评估供应链风险
    spec = state.get('recommended_spec', {})
    sc_risks_cfg = get_config("risk_assessment.supply_chain_risks", {})

    supply_chain_risks = []

    # 检查特殊材质
    material = spec.get('材质', '')
    tpe_cfg = sc_risks_cfg.get("tpe_material", {})
    if any(kw in material for kw in tpe_cfg.get("material_keywords", [])):
        supply_chain_risks.append(tpe_cfg["risk"])
        print(f"      ℹ️  材料供应: TPE材料需确保稳定供应")

    # 检查特殊工艺
    thickness = spec.get('厚度', '')
    thick_cfg = sc_risks_cfg.get("thick_spec", {})
    if any(kw in thickness for kw in thick_cfg.get("thickness_keywords", [])):
        supply_chain_risks.append(thick_cfg["risk"])
        if "avoidance" in thick_cfg:
            avoidance_plan['供应链准备'] = thick_cfg["avoidance"]
        print(f"      ⚠️  生产工艺: 12mm超厚需要特殊模具")
    
    for risk in supply_chain_risks:
        risk_items.append(risk)
    
    if not supply_chain_risks:
        print(f"      ✅ 供应链风险低")
    
    # ==================== 6. 市场竞争风险评估 ====================
    print(f"\n   🔍 [2.5] 市场竞争风险评估...")

    market_metrics = state.get('market_metrics', {})
    top3_concentration = market_metrics.get('top3_concentration', 0)
    comp_cfg = get_config("risk_assessment.competition_risk", {})

    competition_risks = []

    if top3_concentration > comp_cfg["high_concentration"]["min_rate"]:
        competition_risks.append({
            'type': '竞争风险',
            'detail': f'头部集中度高({top3_concentration*100:.0f}%)，大品牌垄断市场',
            'severity': comp_cfg["high_concentration"]["severity"],
            'action': comp_cfg["high_concentration"]["action"]
        })
        print(f"      ⚠️  竞争激烈: 头部集中度{top3_concentration*100:.0f}%")
    elif top3_concentration > comp_cfg["medium_concentration"]["min_rate"]:
        competition_risks.append({
            'type': '竞争风险',
            'detail': f'中等集中度({top3_concentration*100:.0f}%)，存在一定竞争压力',
            'severity': comp_cfg["medium_concentration"]["severity"],
            'action': comp_cfg["medium_concentration"]["action"]
        })
        print(f"      ℹ️  竞争中等: 头部集中度{top3_concentration*100:.0f}%")
    else:
        print(f"      ✅ 竞争环境良好: 头部集中度{top3_concentration*100:.0f}%")

    # 检查价格战风险
    price_distribution = market_metrics.get('price_distribution', {})
    main_price_band = max(price_distribution.items(), key=lambda x: x[1]) if price_distribution else None
    pw_cfg = comp_cfg.get("price_war", {})

    if main_price_band and main_price_band[1] > pw_cfg.get("max_share", 0.60):
        competition_risks.append({
            'type': '价格战风险',
            'detail': f'{main_price_band[0]}价格带占比{main_price_band[1]*100:.0f}%，可能存在价格战',
            'severity': pw_cfg.get("severity", "medium"),
            'action': pw_cfg.get("action", "避免进入主流价格带，选择差异化定位")
        })
        avoidance_plan.setdefault('竞争策略', pw_cfg.get("avoidance_strategy", "避开主流价格带，强调产品独特价值"))
        print(f"      ⚠️  价格战风险: {main_price_band[0]}占比过高")
    
    for risk in competition_risks:
        risk_items.append(risk)
    
    # ==================== 7. 判断风险等级 ====================
    print(f"\n   📊 综合风险评估...")
    
    # 统计各 severity 级别的风险数量
    critical_count = sum(1 for r in risk_items if r.get('severity') == 'critical')
    high_count = sum(1 for r in risk_items if r.get('severity') == 'high')
    medium_count = sum(1 for r in risk_items if r.get('severity') == 'medium')
    low_count = sum(1 for r in risk_items if r.get('severity') == 'low')
    
    print(f"      严重风险: {critical_count}个")
    print(f"      高危风险: {high_count}个")
    print(f"      中危风险: {medium_count}个")
    print(f"      低危风险: {low_count}个")
    
    # 判断风险等级
    if critical_count > 0 or (high_count > 0 and not avoidance_plan):
        # 有严重风险，或高危风险但无法规避
        risk_level = "高危"
    elif high_count > 0 and avoidance_plan:
        # 有高危风险但可以规避
        risk_level = "中危"
    elif medium_count > 0:
        # 只有中等风险（可改进的）
        risk_level = "中危"
    else:
        # 低风险或无风险
        risk_level = "低危"
    
    state['risk_level'] = risk_level
    state['risk_items'] = risk_items
    state['avoidance_plan'] = avoidance_plan
    
    # ==================== 8. 输出风险总结 ====================
    print(f"\n   🎯 风险等级: {risk_level}")
    
    if risk_level == "高危":
        print(f"      ❌ 存在严重风险，建议谨慎评估")
    elif risk_level == "中危":
        print(f"      ⚠️  存在可控风险，需执行规避方案")
    else:
        print(f"      ✅ 风险较低，可以推进")
    
    print(f"\n   📋 风险清单 ({len(risk_items)}项):")
    for i, risk in enumerate(risk_items, 1):
        severity_icon = {
            'critical': '🔴',
            'high': '⚠️ ',
            'medium': '🟡',
            'low': 'ℹ️ '
        }.get(risk.get('severity', 'low'), '•')
        
        print(f"      {i}. {severity_icon} [{risk['type']}] {risk['detail']}")
        if 'action' in risk:
            print(f"         → 建议: {risk['action']}")
    
    if avoidance_plan:
        print(f"\n   🛡️  规避方案:")
        for strategy, action in avoidance_plan.items():
            print(f"      • {strategy}: {action}")
    
    print(f"\n   {'='*70}")
    
    return state


def supplier_matching_node(state: ProductDecisionState) -> ProductDecisionState:
    """
    第五步：供应链匹配
    
    寻找并评估潜在供应商：
    - 1688供应商搜索
    - 供应商资质审核
    - 综合评分计算
    - 最优供应商选择
    
    Args:
        state: 当前状态，包含recommended_spec
        
    Returns:
        更新后的状态，包含供应商列表和选中的供应商
    """
    print(f"\n🏭 [Step 5] 正在匹配供应链...")
    
    # ==================== 1. 获取产品规格 ====================
    recommended_spec = state.get('recommended_spec', {})
    keyword = state.get('keyword', '')
    
    print(f"\n   📦 产品规格:")
    for key, value in recommended_spec.items():
        print(f"      • {key}: {value}")
    
    # ==================== 2. 模拟1688供应商搜索 ====================
    # 在实际应用中，这里应该调用1688 API或供应商数据库
    print(f"\n   🔍 正在搜索1688供应商...")
    
    # Mock数据：根据产品类型返回不同的供应商
    suppliers_cfg = get_config("supplier_matching.mock_suppliers", {})
    if 'yoga mat' in keyword.lower() or '瑜伽垫' in keyword:
        raw_suppliers = suppliers_cfg.get("yoga_mat", [])
    else:
        raw_suppliers = suppliers_cfg.get("general", [])
    
    print(f"   ✅ 找到 {len(raw_suppliers)} 家供应商\n")
    
    # ==================== 3. 供应商评分系统 ====================
    print(f"   📊 开始供应商评分...\n")
    
    supplier_list = []
    
    weights = get_config("supplier_matching.scoring_weights")
    thresh = get_config("supplier_matching.thresholds")
    max_total = sum(weights.values())

    for idx, raw_supplier in enumerate(raw_suppliers, 1):
        score_details = {}
        total_score = 0

        # 3.1 供应商类型评分
        if raw_supplier['type'] == '源头工厂':
            type_score = thresh["supplier_type"]["factory_score"]
            type_note = "源头工厂，无中间商"
        else:
            type_score = thresh["supplier_type"]["trader_score"]
            type_note = "贸易商，有中间环节"

        score_details['supplier_type'] = {
            'score': type_score,
            'max': weights["supplier_type"],
            'note': type_note
        }
        total_score += type_score

        # 3.2 回头率评分
        return_rate = raw_supplier['return_rate']
        rr_t = thresh["return_rate"]
        if return_rate >= rr_t["high"]["min"]:
            return_score = rr_t["high"]["score"]
            return_note = f"回头率{return_rate*100:.0f}%，客户忠诚度高"
        elif return_rate >= rr_t["medium"]["min"]:
            return_score = rr_t["medium"]["score"]
            return_note = f"回头率{return_rate*100:.0f}%，中等水平"
        elif return_rate >= rr_t["low"]["min"]:
            return_score = rr_t["low"]["score"]
            return_note = f"回头率{return_rate*100:.0f}%，偏低"
        else:
            return_score = rr_t["poor"]["score"]
            return_note = f"回头率{return_rate*100:.0f}%，较低"

        score_details['return_rate'] = {
            'score': return_score,
            'max': weights["return_rate"],
            'note': return_note
        }
        total_score += return_score

        # 3.3 纠纷率评分
        dispute_rate = raw_supplier['dispute_rate']
        dr_t = thresh["dispute_rate"]
        if dispute_rate <= dr_t["low"]["max"]:
            dispute_score = dr_t["low"]["score"]
            dispute_note = f"纠纷率{dispute_rate*100:.1f}%，非常低"
        elif dispute_rate <= dr_t["medium_low"]["max"]:
            dispute_score = dr_t["medium_low"]["score"]
            dispute_note = f"纠纷率{dispute_rate*100:.1f}%，较低"
        elif dispute_rate <= dr_t["medium"]["max"]:
            dispute_score = dr_t["medium"]["score"]
            dispute_note = f"纠纷率{dispute_rate*100:.1f}%，中等"
        else:
            dispute_score = dr_t["high"]["score"]
            dispute_note = f"纠纷率{dispute_rate*100:.1f}%，较高"

        score_details['dispute_rate'] = {
            'score': dispute_score,
            'max': weights["dispute_rate"],
            'note': dispute_note
        }
        total_score += dispute_score

        # 3.4 经营年限评分
        years = raw_supplier['years_in_business']
        yb_t = thresh["years_in_business"]
        if years >= yb_t["experienced"]["min"]:
            years_score = yb_t["experienced"]["score"]
            years_note = f"经营{years}年，经验丰富"
        elif years >= yb_t["moderate"]["min"]:
            years_score = yb_t["moderate"]["score"]
            years_note = f"经营{years}年，经验适中"
        elif years >= yb_t["average"]["min"]:
            years_score = yb_t["average"]["score"]
            years_note = f"经营{years}年，经验一般"
        else:
            years_score = yb_t["new"]["score"]
            years_note = f"经营{years}年，经验较少"

        score_details['years_in_business'] = {
            'score': years_score,
            'max': weights["years_in_business"],
            'note': years_note
        }
        total_score += years_score

        # 3.5 响应速度评分
        response_rate = raw_supplier['response_rate']
        rs_t = thresh["response_rate"]
        if response_rate >= rs_t["fast"]["min"]:
            response_score = rs_t["fast"]["score"]
            response_note = f"响应率{response_rate*100:.0f}%，非常快"
        elif response_rate >= rs_t["moderate"]["min"]:
            response_score = rs_t["moderate"]["score"]
            response_note = f"响应率{response_rate*100:.0f}%，较快"
        else:
            response_score = rs_t["slow"]["score"]
            response_note = f"响应率{response_rate*100:.0f}%，一般"

        score_details['response_rate'] = {
            'score': response_score,
            'max': weights["response_rate"],
            'note': response_note
        }
        total_score += response_score

        # 3.6 交货速度评分
        delivery_speed = raw_supplier['delivery_speed']
        delivery_score = int(delivery_speed)
        delivery_note = f"交货评分{delivery_speed}/5.0"

        score_details['delivery_speed'] = {
            'score': delivery_score,
            'max': weights["delivery_speed"],
            'note': delivery_note
        }
        total_score += delivery_score

        # 计算最终评分（转换为百分制）
        final_score = int((total_score / max_total) * 100)
        
        # 构建供应商对象
        supplier = {
            'name': raw_supplier['name'],
            'type': raw_supplier['type'],
            'price': raw_supplier['price'],
            'moq': raw_supplier['moq'],
            'return_rate': raw_supplier['return_rate'],
            'dispute_rate': raw_supplier['dispute_rate'],
            'years_in_business': raw_supplier['years_in_business'],
            'response_rate': raw_supplier['response_rate'],
            'delivery_speed': raw_supplier['delivery_speed'],
            'location': raw_supplier['location'],
            'main_products': raw_supplier['main_products'],
            'certifications': raw_supplier['certifications'],
            'score': final_score,
            'score_details': score_details
        }
        
        supplier_list.append(supplier)
        
        # 输出评分详情
        print(f"   {idx}. {raw_supplier['name']} ({raw_supplier['type']})")
        print(f"      综合评分: {final_score}/100")
        print(f"      • 供应商类型: {type_score}/25 - {type_note}")
        print(f"      • 回头率: {return_score}/25 - {return_note}")
        print(f"      • 纠纷率: {dispute_score}/20 - {dispute_note}")
        print(f"      • 经营年限: {years_score}/15 - {years_note}")
        print(f"      • 响应速度: {response_score}/10 - {response_note}")
        print(f"      • 交货速度: {delivery_score}/5 - {delivery_note}")
        print()
    
    state['supplier_list'] = supplier_list
    
    # ==================== 4. 选择最佳供应商 ====================
    print(f"   🏆 选择最佳供应商...\n")
    
    # 按综合评分排序
    sorted_suppliers = sorted(supplier_list, key=lambda x: x['score'], reverse=True)
    
    selected_supplier = sorted_suppliers[0]
    state['selected_supplier'] = selected_supplier
    
    print(f"   ✅ 选中供应商: {selected_supplier['name']}")
    print(f"      综合评分: {selected_supplier['score']}/100")
    print(f"      供应商类型: {selected_supplier['type']}")
    print(f"      单价: ¥{selected_supplier['price']}")
    print(f"      MOQ: {selected_supplier['moq']}件")
    print(f"      回头率: {selected_supplier['return_rate']*100:.0f}%")
    print(f"      纠纷率: {selected_supplier['dispute_rate']*100:.1f}%")
    print(f"      所在地: {selected_supplier['location']}")
    print(f"      认证: {', '.join(selected_supplier['certifications'])}")
    
    # ==================== 5. 供应商对比分析 ====================
    print(f"\n   📊 供应商对比分析:")
    print(f"   {'='*80}")
    print(f"   {'指标':<15} ", end='')
    for i, sup in enumerate(sorted_suppliers, 1):
        marker = " ← 选中" if i == 1 else ""
        print(f"{sup['name'][:12]:<18}", end='')
    print()
    print(f"   {'-'*80}")
    
    # 价格对比
    print(f"   {'单价(¥)':<15} ", end='')
    for sup in sorted_suppliers:
        print(f"¥{sup['price']:<16.1f}", end='')
    print()
    
    # MOQ对比
    print(f"   {'MOQ':<15} ", end='')
    for sup in sorted_suppliers:
        print(f"{sup['moq']:<18}", end='')
    print()
    
    # 回头率对比
    print(f"   {'回头率':<15} ", end='')
    for sup in sorted_suppliers:
        print(f"{sup['return_rate']*100:<17.0f}%", end='')
    print()
    
    # 纠纷率对比
    print(f"   {'纠纷率':<15} ", end='')
    for sup in sorted_suppliers:
        print(f"{sup['dispute_rate']*100:<17.1f}%", end='')
    print()
    
    # 综合评分对比
    print(f"   {'综合评分':<15} ", end='')
    for sup in sorted_suppliers:
        print(f"{sup['score']:<18}", end='')
    print()
    
    print(f"   {'='*80}")
    
    # ==================== 6. 采购建议 ====================
    print(f"\n   💡 采购建议:")

    # 计算首批订单建议
    moq = selected_supplier['moq']
    recommended_order_qty = moq  # 首次订单建议按MOQ订购

    estimated_cost = recommended_order_qty * selected_supplier['price']
    pa = get_config("supplier_matching.procurement_advice", {})

    print(f"      • 首次订单数量: {recommended_order_qty}件 (按MOQ)")
    print(f"      • 预计采购成本: ¥{estimated_cost:,.0f}")
    print(f"      • 建议备货周期: {pa.get('lead_time_days_min', 30)}-{pa.get('lead_time_days_max', 45)}天 (含生产+海运)")
    print(f"      • 质量检验: 建议第三方验货 (费用约{pa.get('inspection_cost', '¥500-800')})")
    
    # 风险提示
    if selected_supplier['type'] == '贸易商':
        print(f"      ⚠️  注意: 选中供应商为贸易商，建议核实其上游工厂资质")
    
    if selected_supplier['dispute_rate'] > 0.02:
        print(f"      ⚠️  注意: 纠纷率偏高({selected_supplier['dispute_rate']*100:.1f}%)，建议加强合同约束")
    
    print(f"\n   {'='*70}")
    
    return state


def final_decision_node(state: ProductDecisionState) -> ProductDecisionState:
    """
    第六步：最终决策
    
    综合所有维度的分析结果，给出最终决策：
    - 计算综合评分
    - 生成决策建议
    - 制定行动清单
    """
    print("✅ [Step 6] 正在生成最终决策...")
    
    # 综合评分算法（可根据业务需求调整权重）
    weights = get_config("final_decision.weights", {})
    market_weight = weights.get("market", 0.25)
    profit_weight = weights.get("profit", 0.30)
    risk_weight = weights.get("risk", 0.25)
    supply_weight = weights.get("supply", 0.20)

    # 市场得分
    market_score = state['market_score']

    # 利润得分（基于毛利率）
    profit_score = min(int(state['unit_margin'] * 100 * 2), 100)

    # 风险得分（风险越低得分越高）
    risk_score_map = get_config("final_decision.risk_score_map", {})
    risk_score = risk_score_map.get(state['risk_level'], 50)

    # 供应链得分（基于供应商评分）
    supply_score = state['selected_supplier'].get('score', 70)

    # 计算加权总分
    final_score = int(
        market_score * market_weight +
        profit_score * profit_weight +
        risk_score * risk_weight +
        supply_score * supply_weight
    )

    state['final_score'] = final_score

    # 根据综合评分做出决策
    dt = get_config("final_decision.decision_thresholds", {})
    if final_score >= dt.get("recommend", 75):
        state['final_decision'] = '建议进入'
    elif final_score >= dt.get("wait", 60):
        state['final_decision'] = '观望'
    else:
        state['final_decision'] = '不建议进入'
    
    # 生成行动清单
    state['action_items'] = []
    
    if state['final_decision'] == '建议进入':
        state['action_items'].extend([
            f"联系供应商 {state['selected_supplier']['name']} 获取样品",
            '启动专利FTO分析',
            '准备FCC和CE认证材料',
            '制定首批订单计划（建议MOQ: {}）'.format(
                state['selected_supplier']['moq']
            ),
            '设计产品包装和Listing页面',
            '制定营销推广计划'
        ])
    elif state['final_decision'] == '观望':
        state['action_items'].extend([
            '继续监控市场动态',
            '优化产品差异化方案',
            '寻找更优成本的供应商',
            '等待更有利的市场时机'
        ])
    else:
        state['action_items'].extend([
            '放弃当前产品方向',
            '重新选择关键词进行调研',
            '考虑其他细分市场'
        ])
    
    # ==================== 输出详细决策报告 ====================
    print(f"\n{'='*80}")
    print(f"🎯 最终决策报告")
    print(f"{'='*80}")
    
    # 产品总结
    print(f"\n📦 产品规格总结:")
    print(f"   关键词: {state.get('keyword', 'N/A')}")
    
    recommended_spec = state.get('recommended_spec', {})
    if recommended_spec:
        print(f"   具体规格:")
        for key, value in recommended_spec.items():
            print(f"      • {key}: {value}")
    
    # 定价策略
    recommended_price = state.get('recommended_price', 0)
    print(f"\n💰 定价策略:")
    print(f"   建议售价: ${recommended_price}")
    print(f"   采购成本: ¥{state.get('procurement_cost', 0)}/件")
    print(f"   预期毛利率: {state.get('unit_margin', 0)*100:.1f}%")
    
    # 差异化卖点
    differentiation = state.get('differentiation', [])
    if differentiation:
        print(f"\n🎨 核心差异化卖点:")
        for i, dp in enumerate(differentiation, 1):
            print(f"   {i}. {dp}")
    
    # 供应链信息
    selected_supplier = state.get('selected_supplier', {})
    if selected_supplier:
        print(f"\n🏭 供应链方案:")
        print(f"   供应商: {selected_supplier.get('name', 'N/A')}")
        print(f"   类型: {selected_supplier.get('type', 'N/A')}")
        print(f"   MOQ: {selected_supplier.get('moq', 0)}件")
        print(f"   综合评分: {selected_supplier.get('score', 0)}/100")
        
        # 首批订单建议
        moq = selected_supplier.get('moq', 0)
        price = selected_supplier.get('price', 0)
        if moq > 0 and price > 0:
            total_cost = moq * price
            print(f"   首批订单: {moq}件 × ¥{price}/件 = ¥{total_cost:,.0f}")
    
    # 风险评估
    risk_level = state.get('risk_level', 'N/A')
    risk_items = state.get('risk_items', [])
    avoidance_plan = state.get('avoidance_plan', {})
    
    print(f"\n⚠️  风险评估:")
    print(f"   风险等级: {risk_level}")
    print(f"   风险项数: {len(risk_items)}个")
    
    if avoidance_plan:
        print(f"   规避方案:")
        for strategy, action in avoidance_plan.items():
            print(f"      • {strategy}: {action}")
    
    # 关键时间节点
    te = get_config("final_decision.time_estimates", {})
    print(f"\n📅 关键时间节点:")
    print(f"   • 样品确认: {te.get('sample_confirmation', '2-3周')}")
    print(f"   • 大货生产: {te.get('production', '15-20天')}")
    print(f"   • 海运到货: {te.get('shipping', '30-45天')}")
    print(f"   • 预计上架: {te.get('expected_listing', '2-3个月后')}")
    
    # 盈利预测
    print(f"\n📊 盈利预测（中性场景）:")
    unit_margin = state.get('unit_margin', 0)
    if moq > 0 and price > 0 and recommended_price > 0:
        # 估算单件利润（美元）
        estimated_unit_profit = recommended_price * unit_margin
        total_profit = estimated_unit_profit * moq
        
        print(f"   单件利润: ~${estimated_unit_profit:.2f}")
        print(f"   首批预期利润: ~${total_profit:.2f} (约¥{total_profit*7.3:,.0f})")
        print(f"   投资回报率: ~{unit_margin*100:.0f}%")
    
    # 最终决策
    final_decision = state.get('final_decision', '')
    final_score = state.get('final_score', 0)
    
    print(f"\n{'='*80}")
    print(f"🎯 最终决策: {final_decision}")
    print(f"   综合评分: {final_score}/100")
    
    if final_decision == '建议进入':
        print(f"\n✅ 决策建议:")
        print(f"   该产品具有良好的市场潜力和利润空间，建议立即启动。")
        print(f"   请按照行动清单逐步执行，重点关注:")
        print(f"   1. 尽快联系供应商确认样品")
        print(f"   2. 提前准备相关认证材料")
        print(f"   3. 制定详细的产品上市计划")
    elif final_decision == '观望':
        print(f"\n⚠️  决策建议:")
        print(f"   该产品存在一定不确定性，建议继续观察市场。")
        print(f"   可以考虑:")
        print(f"   1. 小批量试单验证市场反应")
        print(f"   2. 优化产品差异化方案")
        print(f"   3. 寻找更具竞争力的供应商")
    else:
        print(f"\n❌ 决策建议:")
        print(f"   该产品不符合进入标准，不建议投入资源。")
        print(f"   建议:")
        print(f"   1. 重新选择关键词进行调研")
        print(f"   2. 考虑其他细分市场")
        print(f"   3. 总结本次分析经验")
    
    # 行动清单
    action_items = state.get('action_items', [])
    if action_items:
        print(f"\n📋 行动清单 ({len(action_items)}项):")
        for i, item in enumerate(action_items, 1):
            print(f"   {i}. {item}")
    
    print(f"\n{'='*80}")
    print(f"✨ 选品决策分析完成！")
    print(f"{'='*80}\n")
    
    return state


# ==================== 路由逻辑 ====================

def should_continue(state: ProductDecisionState) -> str:
    """
    判断是否应该继续执行下一步
    
    如果某一步骤的决策为"拒绝"，则提前终止流程
    """
    term = get_config("workflow.termination", {})

    # 检查市场洞察结果
    if state.get('market_decision') == '拒绝':
        print("❌ 市场洞察未通过，终止流程")
        cfg = term.get("market_failure", {})
        state['final_decision'] = '不建议进入'
        state['final_score'] = cfg.get("final_score", 0)
        state['action_items'] = cfg.get("action_items", [])
        return 'end'

    # 检查利润测算结果
    if state.get('profit_decision') == '拒绝':
        print("❌ 利润测算未通过，终止流程")
        cfg = term.get("profit_failure", {})
        state['final_decision'] = '不建议进入'
        state['final_score'] = cfg.get("final_score", 30)
        state['action_items'] = cfg.get("action_items", [])
        return 'end'

    # 检查风险等级
    if state.get('risk_level') == '高危':
        print("❌ 风险等级过高，终止流程")
        cfg = term.get("risk_failure", {})
        state['final_decision'] = '不建议进入'
        state['final_score'] = cfg.get("final_score", 20)
        state['action_items'] = cfg.get("action_items", [])
        return 'end'
    
    return 'continue'


# ==================== 构建工作流图 ====================

def create_decision_workflow() -> StateGraph:
    """
    创建跨境电商选品决策工作流
    
    工作流包含六个节点：
    1. market_insight - 市场洞察
    2. product_mining - 产品挖掘
    3. profit_calculation - 利润测算
    4. risk_scan - 风险扫描
    5. supply_chain_match - 供应链匹配
    6. final_decision - 最终决策
    """
    
    # 创建状态图
    workflow = StateGraph(ProductDecisionState)
    
    # 添加节点
    workflow.add_node('market_insight', market_insight_node)
    workflow.add_node('product_mining', product_mining_node)
    workflow.add_node('profit_calculation', profit_calculation_node)
    workflow.add_node('risk_assessment', risk_assessment_node)
    workflow.add_node('supply_chain_match', supplier_matching_node)
    workflow.add_node('final_decision', final_decision_node)
    
    # 设置入口点
    workflow.set_entry_point('market_insight')
    
    # 添加边（线性流程）
    workflow.add_edge('market_insight', 'product_mining')
    workflow.add_edge('product_mining', 'profit_calculation')
    workflow.add_edge('profit_calculation', 'risk_assessment')
    workflow.add_edge('risk_assessment', 'supply_chain_match')
    workflow.add_edge('supply_chain_match', 'final_decision')
    workflow.add_edge('final_decision', END)
    
    # 编译工作流
    app = workflow.compile()
    
    return app


# ==================== Agent 主类 ====================

class CrossBorderDecisionAgent:
    """
    跨境电商选品决策 Agent
    
    使用示例：
        agent = CrossBorderDecisionAgent()
        result = agent.run(keyword="wireless earbuds")
    """
    
    def __init__(self):
        """初始化 Agent，创建工作流图"""
        self.workflow = create_decision_workflow()
    
    def run(self, keyword: str) -> Dict[str, Any]:
        """
        运行选品决策流程
        
        Args:
            keyword: 产品关键词
            
        Returns:
            完整的决策结果字典
        """
        print(f"\n{'='*60}")
        print(f"🚀 开始跨境电商选品决策分析")
        print(f"📦 产品关键词: {keyword}")
        print(f"{'='*60}\n")
        
        # 初始化状态
        defaults = get_config("general.initial_state_defaults", {})
        initial_state = {'keyword': keyword}
        for k, v in defaults.items():
            initial_state[k] = v
        
        # 执行工作流
        try:
            result = self.workflow.invoke(initial_state)
            
            print(f"\n{'='*60}")
            print(f"✅ 决策分析完成")
            print(f"{'='*60}")
            print(f"\n📊 综合评分: {result['final_score']}/100")
            print(f"🎯 最终决策: {result['final_decision']}")
            print(f"\n📋 行动清单:")
            for i, item in enumerate(result['action_items'], 1):
                print(f"   {i}. {item}")
            print(f"\n{'='*60}\n")
            
            return result
            
        except Exception as e:
            print(f"\n❌ 决策分析失败: {str(e)}")
            raise


# ==================== 测试代码 ====================

if __name__ == '__main__':
    # 创建 Agent 实例
    agent = CrossBorderDecisionAgent()
    
    # 运行选品决策
    result = agent.run(keyword="wireless earbuds")
    
    # 打印详细结果
    print("\n详细结果:")
    print(f"市场评分: {result['market_score']}")
    print(f"市场决策: {result['market_decision']}")
    print(f"建议售价: ${result['recommended_price']}")
    print(f"毛利率: {result['unit_margin']*100:.1f}%")
    print(f"风险等级: {result['risk_level']}")
    print(f"选中供应商: {result['selected_supplier'].get('name', 'N/A')}")
