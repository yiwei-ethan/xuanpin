"""
跨境电商选品决策系统 - 节点单元测试
使用 pytest 运行：pytest tests/test_nodes.py -v
"""

import pytest
from decision_agent import (
    market_insight_node,
    product_mining_node,
    profit_calculation_node,
    risk_assessment_node,
    supplier_matching_node,
    final_decision_node,
)
from tests.conftest import (
    create_market_insight_state,
    create_product_mining_state,
    create_profit_calculation_state,
    create_risk_assessment_state,
    create_supplier_matching_state,
    create_final_decision_high_state,
    create_final_decision_medium_state,
    create_final_decision_low_state,
)


class TestMarketInsight:
    """Step 1: 市场洞察节点测试"""

    def test_should_pass_with_default_data(self):
        """使用默认 mock 数据应获得评分 >=60 并通过"""
        state = create_market_insight_state("yoga mat")
        result = market_insight_node(state)

        assert result["market_decision"] == "通过"
        assert result["market_score"] >= 60
        assert len(result["market_opportunities"]) > 0
        assert len(result["market_risks"]) > 0

    def test_output_has_required_keys(self):
        """验证输出包含所有必需的字段"""
        state = create_market_insight_state("yoga mat")
        result = market_insight_node(state)

        assert "market_metrics" in result
        assert "monthly_sales" in result["market_metrics"]
        assert "top3_concentration" in result["market_metrics"]
        assert "new_product_rate" in result["market_metrics"]
        assert "price_distribution" in result["market_metrics"]
        assert "brand_count" in result["market_metrics"]


class TestProductMining:
    """Step 2: 产品挖掘节点测试"""

    def test_should_find_pain_points_and_specs(self):
        """应能找到痛点、规格缺口并生成推荐规格"""
        state = create_product_mining_state("yoga mat")
        result = product_mining_node(state)

        assert len(result["pain_points"]) > 0, "应有痛点分析"
        assert len(result["spec_gap"]) > 0, "应有规格分布"
        assert len(result["recommended_spec"]) > 0, "应有推荐规格"
        assert result["recommended_price"] > 0, "应有建议售价"

    def test_should_generate_differentiation_points(self):
        """差异化卖点应不少于 2 个"""
        state = create_product_mining_state("yoga mat")
        result = product_mining_node(state)

        assert len(result["differentiation"]) >= 2, "差异化卖点应不少于 2 个"


class TestProfitCalculation:
    """Step 3: 利润测算节点测试"""

    def test_should_calculate_three_scenarios(self, price=29.99):
        """应生成三档场景（保守/中性/乐观）"""
        state = create_profit_calculation_state(price)
        result = profit_calculation_node(state)

        assert result["procurement_cost"] == 16.5
        assert result["head_freight"] == 1.20
        assert len(result["profit_scenarios"]) == 3
        for scenario in ("conservative", "neutral", "optimistic"):
            assert scenario in result["profit_scenarios"]
            data = result["profit_scenarios"][scenario]
            assert "gross_margin" in data
            assert "net_profit" in data
            assert "roi" in data

    def test_neutral_margin_matches_unit_margin(self, price=29.99):
        """中性场景毛利率应等于 unit_margin"""
        state = create_profit_calculation_state(price)
        result = profit_calculation_node(state)

        neutral_margin = result["profit_scenarios"]["neutral"]["gross_margin"]
        assert result["unit_margin"] == neutral_margin

    @pytest.mark.parametrize("price,expected", [
        (29.99, "通过"),  # 中性毛利率 ~36% >= 20%
        (19.99, "通过"),  # 中性毛利率 ~25% >= 20%
    ])
    def test_profit_decision_by_price(self, price, expected):
        """不同售价应产生对应的利润决策"""
        state = create_profit_calculation_state(price)
        result = profit_calculation_node(state)

        neutral_margin = result["profit_scenarios"]["neutral"]["gross_margin"]
        if neutral_margin >= 0.20:
            assert result["profit_decision"] == "通过"
        elif neutral_margin >= 0.15:
            assert result["profit_decision"] == "边缘"
        else:
            assert result["profit_decision"] == "拒绝"


class TestRiskAssessment:
    """Step 4: 风险扫描节点测试"""

    def test_should_detect_risks(self):
        """应检测到风险项并生成规避方案"""
        state = create_risk_assessment_state("yoga mat")
        result = risk_assessment_node(state)

        assert result["risk_level"] in ("高危", "中危", "低危")
        assert len(result["risk_items"]) > 0, "应有风险项"
        assert len(result["avoidance_plan"]) > 0, "应有规避方案"

    @pytest.mark.parametrize("keyword", [
        "lululemon yoga mat",
        "manduka yoga mat",
    ])
    def test_should_detect_trademark_risk(self, keyword):
        """含注册商标的关键词应触发商标风险"""
        state = create_risk_assessment_state(keyword)
        result = risk_assessment_node(state)

        trademark_found = any(
            "商标" in risk["type"] or keyword.split()[0].lower() in risk["detail"].lower()
            for risk in result["risk_items"]
        )
        assert trademark_found, f"关键词 '{keyword}' 应检测到商标风险"


class TestSupplierMatching:
    """Step 5: 供应链匹配节点测试"""

    def test_should_find_and_score_suppliers(self):
        """应找到至少 2 家供应商并给出评分"""
        state = create_supplier_matching_state("yoga mat")
        result = supplier_matching_node(state)

        assert len(result["supplier_list"]) >= 2, "应找到至少 2 家供应商"

    def test_should_select_highest_scored_supplier(self):
        """应选中评分最高的供应商"""
        state = create_supplier_matching_state("yoga mat")
        result = supplier_matching_node(state)

        selected = result["selected_supplier"]
        assert "name" in selected
        assert "score" in selected
        max_score = max(s["score"] for s in result["supplier_list"])
        assert selected["score"] == max_score, "应选中评分最高的供应商"

    def test_score_details_are_complete(self):
        """供应商评分应包含全部 6 个维度"""
        state = create_supplier_matching_state("yoga mat")
        result = supplier_matching_node(state)

        score_details = result["selected_supplier"]["score_details"]
        required_metrics = [
            "supplier_type", "return_rate", "dispute_rate",
            "years_in_business", "response_rate", "delivery_speed",
        ]
        for metric in required_metrics:
            assert metric in score_details, f"评分应包含 {metric}"
            assert "score" in score_details[metric]
            assert "max" in score_details[metric]
            assert "note" in score_details[metric]


class TestFinalDecision:
    """Step 6: 最终决策节点测试"""

    def test_high_score_should_recommend(self):
        """高分场景（~84）应建议进入"""
        state = create_final_decision_high_state()
        result = final_decision_node(state)

        assert result["final_decision"] == "建议进入"
        assert result["final_score"] >= 75
        assert len(result["action_items"]) > 0

    def test_medium_score_should_wait(self):
        """中分场景（~62）应观望"""
        state = create_final_decision_medium_state()
        result = final_decision_node(state)

        assert result["final_decision"] == "观望"
        assert 60 <= result["final_score"] < 75
        assert len(result["action_items"]) > 0

    def test_low_score_should_reject(self):
        """低分场景（~41）应不建议进入"""
        state = create_final_decision_low_state()
        result = final_decision_node(state)

        assert result["final_decision"] == "不建议进入"
        assert result["final_score"] < 60
        assert len(result["action_items"]) > 0

    def test_action_items_contain_supplier_and_patent(self):
        """高分时行动项应包含供应商和专利相关条目"""
        state = create_final_decision_high_state()
        result = final_decision_node(state)

        actions = " ".join(result["action_items"])
        assert "供应商" in actions
        assert "专利" in actions
