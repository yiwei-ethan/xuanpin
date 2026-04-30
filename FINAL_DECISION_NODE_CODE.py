# 这是最终决策节点的完整代码
# 请将其复制到 decision_agent.py 文件中替换现有的 final_decision_node 函数

def final_decision_node(state: ProductDecisionState) -> ProductDecisionState:
    """
    第六步：最终决策
    
    综合所有维度的分析结果，给出最终决策：
    - 计算综合评分（市场30% + 差异化25% + 利润25% + 风险20%）
    - 生成决策建议（建议进入/观望/不建议进入）
    - 制定行动清单
    
    Args:
        state: 当前状态，包含前面所有步骤的输出
        
    Returns:
        更新后的状态，包含最终决策结果
    """
    print(f"\n✅ [Step 6] 正在生成最终决策...")
    
    # ==================== 1. 计算各维度得分 ====================
    print(f"\n   📊 计算综合评分...\n")
    
    # 1.1 市场机会得分（权重30%）
    market_score = state.get('market_score', 0)
    market_weight = 0.30
    
    print(f"   1️⃣  市场机会得分: {market_score}/100 (权重{market_weight*100:.0f}%)")
    print(f"      • 月销量: {state.get('market_metrics', {}).get('monthly_sales', 0):,}")
    print(f"      • 头部集中度: {state.get('market_metrics', {}).get('top3_concentration', 0)*100:.0f}%")
    print(f"      • 新品渗透率: {state.get('market_metrics', {}).get('new_product_rate', 0)*100:.0f}%")
    
    # 1.2 产品差异化得分（权重25%）
    differentiation = state.get('differentiation', [])
    if len(differentiation) >= 3:
        differentiation_score = 85
        diff_note = "差异化卖点充足（≥3个）"
    elif len(differentiation) >= 2:
        differentiation_score = 75
        diff_note = "有一定差异化（2个卖点）"
    elif len(differentiation) == 1:
        differentiation_score = 60
        diff_note = "差异化较弱（仅1个卖点）"
    else:
        differentiation_score = 50
        diff_note = "无明显差异化"
    
    differentiation_weight = 0.25
    
    print(f"\n   2️⃣  产品差异化得分: {differentiation_score}/100 (权重{differentiation_weight*100:.0f}%)")
    print(f"      • 差异化卖点数量: {len(differentiation)}个")
    print(f"      • 评估: {diff_note}")
    if differentiation:
        print(f"      • 核心卖点: {differentiation[0][:50]}")
    
    # 1.3 利润空间得分（权重25%）
    unit_margin = state.get('unit_margin', 0)
    profit_weight = 0.25
    
    if unit_margin > 0.30:
        profit_score = 90
        profit_note = f"毛利率{unit_margin*100:.1f}%，利润丰厚"
    elif unit_margin >= 0.20:
        profit_score = 75
        profit_note = f"毛利率{unit_margin*100:.1f}%，利润良好"
    elif unit_margin >= 0.15:
        profit_score = 60
        profit_note = f"毛利率{unit_margin*100:.1f}%，利润一般"
    else:
        profit_score = 40
        profit_note = f"毛利率{unit_margin*100:.1f}%，利润偏低"
    
    print(f"\n   3️⃣  利润空间得分: {profit_score}/100 (权重{profit_weight*100:.0f}%)")
    print(f"      • 中性场景毛利率: {unit_margin*100:.1f}%")
    print(f"      • 评估: {profit_note}")
    
    # 1.4 风险控制得分（权重20%）
    risk_level = state.get('risk_level', '中危')
    risk_weight = 0.20
    
    risk_score_map = {
        '低危': 85,
        '中危': 65,
        '高危': 30
    }
    risk_score = risk_score_map.get(risk_level, 50)
    
    risk_note_map = {
        '低危': '风险可控',
        '中危': '存在可控风险',
        '高危': '存在重大风险'
    }
    risk_note = risk_note_map.get(risk_level, '风险未知')
    
    print(f"\n   4️⃣  风险控制得分: {risk_score}/100 (权重{risk_weight*100:.0f}%)")
    print(f"      • 风险等级: {risk_level}")
    print(f"      • 评估: {risk_note}")
    print(f"      • 风险项数量: {len(state.get('risk_items', []))}个")
    
    # ==================== 2. 计算综合评分 ====================
    final_score = int(
        market_score * market_weight +
        differentiation_score * differentiation_weight +
        profit_score * profit_weight +
        risk_score * risk_weight
    )
    
    state['final_score'] = final_score
    
    print(f"\n   {'='*70}")
    print(f"   🎯 综合评分计算:")
    print(f"      {market_score} × {market_weight:.0%} = {market_score * market_weight:.1f}")
    print(f"      {differentiation_score} × {differentiation_weight:.0%} = {differentiation_score * differentiation_weight:.1f}")
    print(f"      {profit_score} × {profit_weight:.0%} = {profit_score * profit_weight:.1f}")
    print(f"      {risk_score} × {risk_weight:.0%} = {risk_score * risk_weight:.1f}")
    print(f"      {'─'*40}")
    print(f"      总分: {final_score}/100")
    print(f"   {'='*70}")
    
    # ==================== 3. 生成最终决策 ====================
    if final_score >= 70:
        final_decision = "建议进入"
        decision_icon = "✅"
        decision_color = "绿色"
        decision_advice = "各项指标良好，可以推进项目"
    elif final_score >= 60:
        final_decision = "观望"
        decision_icon = "⚠️"
        decision_color = "黄色"
        decision_advice = "部分指标需优化，建议观望或调整策略"
    else:
        final_decision = "不建议进入"
        decision_icon = "❌"
        decision_color = "红色"
        decision_advice = "存在重大问题，不建议投入资源"
    
    state['final_decision'] = final_decision
    
    print(f"\n   {decision_icon} 最终决策: {final_decision}")
    print(f"      评分等级: {decision_color}")
    print(f"      建议: {decision_advice}")
    
    # ==================== 4. 生成行动清单 ====================
    action_items = []
    
    if final_decision == "建议进入":
        # 4.1 产品设计建议
        recommended_spec = state.get('recommended_spec', {})
        avoidance_plan = state.get('avoidance_plan', {})
        
        spec_desc = ", ".join([f"{k}:{v}" for k, v in list(recommended_spec.items())[:3]])
        action_items.append(f"📦 产品设计: {spec_desc}")
        
        # 专利规避建议
        if '专利规避' in avoidance_plan:
            action_items.append(f"🛡️  专利规避: {avoidance_plan['专利规避']}")
        
        # 4.2 供应链准备
        selected_supplier = state.get('selected_supplier', {})
        if selected_supplier:
            supplier_name = selected_supplier.get('name', '待定')
            supplier_price = selected_supplier.get('price', 0) or selected_supplier.get('unit_price_cny', 0)
            supplier_moq = selected_supplier.get('moq', 0)
            
            action_items.append(f"🏭 供应商: {supplier_name}")
            action_items.append(f"💰 采购价: ¥{supplier_price}/件, MOQ: {supplier_moq}件")
            
            # 首批订单建议
            first_order_qty = supplier_moq
            estimated_cost = first_order_qty * supplier_price
            action_items.append(f"📋 首批订单: {first_order_qty}件, 预计成本¥{estimated_cost:,.0f}")
        
        # 4.3 定价策略
        recommended_price = state.get('recommended_price', 0)
        action_items.append(f"💵 售价策略: ${recommended_price}, 前期10%折扣促销")
        
        # 4.4 时间规划
        action_items.append(f"📅 时间规划: 1个月备货, 2个月海运, 3个月后上架")
        
        # 4.5 营销准备
        action_items.append(f"📢 营销准备: 准备Listing、图片、视频素材")
        
        # 4.6 认证准备
        if '认证准备' in avoidance_plan:
            action_items.append(f"📜 认证准备: {avoidance_plan['认证准备']}")
        
    elif final_decision == "观望":
        action_items.append("🔍 继续监控市场动态和竞争格局")
        action_items.append("💡 优化产品差异化方案，增加卖点")
        action_items.append("🏭 寻找更优成本的供应商")
        action_items.append("📊 等待更有利的市场时机")
        action_items.append("🧪 小批量试单验证市场反应")
        
    else:  # 不建议进入
        action_items.append("❌ 放弃当前产品方向")
        action_items.append("🔄 重新选择关键词进行市场调研")
        action_items.append("📈 考虑其他细分市场或品类")
        action_items.append("💡 总结本次分析经验，优化选品策略")
    
    state['action_items'] = action_items
    
    # ==================== 5. 输出行动清单 ====================
    print(f"\n   📋 行动清单 ({len(action_items)}项):")
    for i, item in enumerate(action_items, 1):
        print(f"      {i}. {item}")
    
    # ==================== 6. 关键成功因素提示 ====================
    print(f"\n   🔑 关键成功因素:")
    
    if final_decision == "建议进入":
        print(f"      • 严格执行专利规避方案")
        print(f"      • 确保产品质量和供应链管理")
        print(f"      • 控制广告成本在预算范围内")
        print(f"      • 密切关注用户反馈和评价")
    elif final_decision == "观望":
        print(f"      • 重点解决利润率问题")
        print(f"      • 加强产品差异化竞争力")
        print(f"      • 降低初期投入风险")
    else:
        print(f"      • 避免在此产品上投入过多资源")
        print(f"      • 转向更有潜力的品类")
    
    # ==================== 7. 风险提示 ====================
    print(f"\n   ⚠️  主要风险提示:")
    risk_items = state.get('risk_items', [])
    high_risks = [r for r in risk_items if r.get('severity') in ['high', 'critical']]
    
    if high_risks:
        for risk in high_risks[:3]:  # 只显示前3个高风险
            print(f"      • [{risk['type']}] {risk['detail'][:60]}")
    else:
        print(f"      • 无重大风险")
    
    # ==================== 8. 输出总结报告 ====================
    print(f"\n{'='*70}")
    print(f"🎉 选品决策分析完成！")
    print(f"{'='*70}")
    print(f"\n📊 最终结果:")
    print(f"   产品关键词: {state.get('keyword', 'N/A')}")
    print(f"   综合评分: {final_score}/100")
    print(f"   最终决策: {final_decision}")
    print(f"   行动项数: {len(action_items)}项")
    
    if final_decision == "建议进入":
        print(f"\n✅ 恭喜！该产品具有较好的市场潜力，建议推进。")
        print(f"   请按照行动清单逐步执行，注意风险控制。")
    elif final_decision == "观望":
        print(f"\n⚠️  该产品存在一定不确定性，建议谨慎评估。")
        print(f"   可以考虑小批量试单或继续优化方案。")
    else:
        print(f"\n❌ 该产品不符合进入标准，建议放弃。")
        print(f"   可以将此次分析经验应用到其他产品的选品中。")
    
    print(f"\n{'='*70}\n")
    
    return state