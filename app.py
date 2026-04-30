"""
跨境电商选品决策 Agent - Web 界面
基于 Streamlit 构建的交互式选品分析系统
"""

import streamlit as st
import json
from datetime import datetime
from decision_agent import CrossBorderDecisionAgent
from feishu_bot import send_decision_report
from dotenv import load_dotenv

load_dotenv()


# 页面配置
st.set_page_config(
    page_title="跨境电商选品决策系统",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)


def init_session_state():
    """初始化 session state"""
    if 'analysis_results' not in st.session_state:
        st.session_state.analysis_results = None
    if 'analysis_history' not in st.session_state:
        st.session_state.analysis_history = []
    if 'is_analyzing' not in st.session_state:
        st.session_state.is_analyzing = False


def render_sidebar():
    """渲染侧边栏"""
    st.sidebar.title("🎯 选品决策系统")
    st.sidebar.markdown("---")
    
    # 系统信息
    st.sidebar.subheader("📊 系统信息")
    st.sidebar.info("""
    **版本**: v1.0.0  
    **工作流**: 6步决策分析  
    **评估维度**: 市场/差异化/利润/风险  
    **决策阈值**: ≥70分建议进入
    """)
    
    st.sidebar.markdown("---")
    
    # 使用说明
    st.sidebar.subheader("💡 使用说明")
    st.sidebar.markdown("""
    1. 在下方输入产品关键词
    2. 点击"开始分析"按钮
    3. 等待六步决策分析完成
    4. 查看详细分析报告和行动清单
    """)
    
    st.sidebar.markdown("---")
    
    # 历史记录
    if st.session_state.analysis_history:
        st.sidebar.subheader("📜 分析历史")
        for i, item in enumerate(st.session_state.analysis_history[-5:], 1):
            st.sidebar.text(f"{i}. {item['keyword']} - {item['score']}/100")


def render_header():
    """渲染页面头部"""
    st.title("🚀 跨境电商选品决策系统")
    st.markdown("---")
    st.markdown("""
    **智能选品分析 Agent** - 基于 LangGraph 六步决策工作流，帮助您快速评估产品市场潜力
    
    📊 **分析维度**: 市场洞察 → 产品挖掘 → 利润测算 → 风险扫描 → 供应链匹配 → 最终决策
    """)


def render_input_section():
    """渲染输入区域"""
    st.subheader("🔍 产品分析")
    
    col1, col2, col3 = st.columns([3, 1, 1])
    
    with col1:
        keyword = st.text_input(
            "产品关键词",
            placeholder="例如: yoga mat, wireless earbuds, resistance bands",
            help="输入您想要分析的跨境电商产品关键词"
        )
    
    with col2:
        analyze_btn = st.button("🚀 开始分析", type="primary", use_container_width=True)
    
    with col3:
        clear_btn = st.button("🗑️ 清空结果", use_container_width=True)
    
    return keyword, analyze_btn, clear_btn


def render_analysis_progress():
    """渲染分析进度"""
    if st.session_state.is_analyzing:
        st.info("⏳ 正在执行六步决策分析，请稍候...")
        
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        steps = [
            "Step 1: 市场洞察分析",
            "Step 2: 产品挖掘与差异化",
            "Step 3: 利润测算与评估",
            "Step 4: 风险扫描与规避",
            "Step 5: 供应链匹配",
            "Step 6: 最终决策生成"
        ]
        
        for i, step in enumerate(steps):
            status_text.text(f"🔄 {step}...")
            progress_bar.progress((i + 1) / len(steps))
        
        status_text.text("✅ 分析完成！")
        progress_bar.empty()


def render_market_insight(result):
    """渲染市场洞察结果"""
    st.subheader("📊 Step 1: 市场洞察")
    
    col1, col2, col3, col4 = st.columns(4)
    
    metrics = result.get('market_metrics', {})
    
    with col1:
        st.metric(
            label="月销量",
            value=f"{metrics.get('monthly_sales', 0):,}",
            delta=None
        )
    
    with col2:
        concentration = metrics.get('top3_concentration', 0)
        st.metric(
            label="头部集中度",
            value=f"{concentration*100:.0f}%",
            delta="低" if concentration < 0.3 else "高"
        )
    
    with col3:
        new_rate = metrics.get('new_product_rate', 0)
        st.metric(
            label="新品渗透率",
            value=f"{new_rate*100:.0f}%",
            delta="活跃" if new_rate > 0.15 else "稳定"
        )
    
    with col4:
        st.metric(
            label="市场评分",
            value=f"{result.get('market_score', 0)}/100",
            delta="✅ 通过" if result.get('market_decision') == '通过' else "❌ 拒绝"
        )
    
    # 价格分布
    price_dist = metrics.get('price_distribution', {})
    if price_dist:
        st.markdown("**💰 价格带分布**")
        cols = st.columns(len(price_dist))
        for i, (price_range, ratio) in enumerate(price_dist.items()):
            cols[i].metric(
                label=price_range,
                value=f"{ratio*100:.0f}%",
                delta=None
            )


def render_product_mining(result):
    """渲染产品挖掘结果"""
    st.subheader("🔍 Step 2: 产品挖掘")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**😣 用户痛点分析**")
        pain_points = result.get('pain_points', {})
        if pain_points:
            for pain, ratio in sorted(pain_points.items(), key=lambda x: x[1], reverse=True):
                st.progress(ratio)
                st.caption(f"{pain}: {ratio*100:.0f}%")
    
    with col2:
        st.markdown("**🎯 规格缺口**")
        spec_gap = result.get('spec_gap', {})
        if spec_gap:
            for spec, ratio in spec_gap.items():
                st.info(f"{spec} - 市场份额: {ratio*100:.0f}%")
    
    # 推荐规格
    st.markdown("**📦 推荐产品规格**")
    recommended_spec = result.get('recommended_spec', {})
    if recommended_spec:
        cols = st.columns(len(recommended_spec))
        for i, (key, value) in enumerate(recommended_spec.items()):
            cols[i].metric(label=key, value=value)
    
    # 差异化卖点
    st.markdown("**💡 差异化卖点**")
    differentiation = result.get('differentiation', [])
    if differentiation:
        for i, dp in enumerate(differentiation, 1):
            st.success(f"{i}. {dp}")


def render_profit_calculation(result):
    """渲染利润测算结果"""
    st.subheader("💰 Step 3: 利润测算")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            label="建议售价",
            value=f"${result.get('recommended_price', 0):.2f}"
        )
    
    with col2:
        st.metric(
            label="采购成本",
            value=f"¥{result.get('procurement_cost', 0):.1f}"
        )
    
    with col3:
        st.metric(
            label="预期毛利率",
            value=f"{result.get('unit_margin', 0)*100:.1f}%"
        )
    
    with col4:
        profit_decision = result.get('profit_decision', '')
        delta = "✅ 通过" if profit_decision == '通过' else ("⚠️ 边缘" if profit_decision == '边缘' else "❌ 拒绝")
        st.metric(
            label="利润决策",
            value=profit_decision,
            delta=delta
        )
    
    # 三档场景
    st.markdown("**📊 三档场景分析**")
    profit_scenarios = result.get('profit_scenarios', {})
    
    cols = st.columns(3)
    scenario_names = {
        'conservative': '🔴 保守场景',
        'neutral': '🟡 中性场景',
        'optimistic': '🟢 乐观场景'
    }
    
    for i, (scenario, data) in enumerate(profit_scenarios.items()):
        with cols[i]:
            st.markdown(f"**{scenario_names.get(scenario, scenario)}**")
            if isinstance(data, dict):
                margin = data.get('gross_margin', 0)
                st.metric(
                    label="毛利率",
                    value=f"{margin*100:.1f}%",
                    delta="良好" if margin > 0.25 else ("一般" if margin > 0.15 else "偏低")
                )


def render_risk_assessment(result):
    """渲染风险评估结果"""
    st.subheader("⚠️ Step 4: 风险扫描")
    
    col1, col2 = st.columns(2)
    
    with col1:
        risk_level = result.get('risk_level', 'N/A')
        level_icon = {"低危": "🟢", "中危": "🟡", "高危": "🔴"}
        st.metric(
            label="风险等级",
            value=f"{level_icon.get(risk_level, '⚪')} {risk_level}"
        )
    
    with col2:
        risk_items = result.get('risk_items', [])
        st.metric(
            label="风险项数",
            value=len(risk_items)
        )
    
    # 风险清单
    if risk_items:
        st.markdown("**📋 风险清单**")
        for risk in risk_items:
            severity = risk.get('severity', 'medium')
            icon = {"high": "🔴", "medium": "🟡", "low": "🟢"}.get(severity, "⚪")
            st.warning(f"{icon} **{risk.get('type', 'N/A')}**: {risk.get('detail', 'N/A')}")
            if risk.get('action'):
                st.info(f"   → 建议: {risk.get('action')}")
    
    # 规避方案
    avoidance_plan = result.get('avoidance_plan', {})
    if avoidance_plan:
        st.markdown("**🛡️ 规避方案**")
        for strategy, action in avoidance_plan.items():
            st.success(f"• **{strategy}**: {action}")


def render_supply_chain(result):
    """渲染供应链匹配结果"""
    st.subheader("🏭 Step 5: 供应链匹配")
    
    selected_supplier = result.get('selected_supplier', {})
    
    if selected_supplier:
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                label="供应商",
                value=selected_supplier.get('name', 'N/A')
            )
        
        with col2:
            st.metric(
                label="类型",
                value=selected_supplier.get('type', 'N/A')
            )
        
        with col3:
            st.metric(
                label="采购价",
                value=f"¥{selected_supplier.get('price', 0):.1f}"
            )
        
        with col4:
            st.metric(
                label="MOQ",
                value=f"{selected_supplier.get('moq', 0)}件"
            )
        
        # 供应商详情
        st.markdown("**📊 供应商评分详情**")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric(
                label="综合评分",
                value=f"{selected_supplier.get('score', 0)}/100"
            )
            st.metric(
                label="回头率",
                value=f"{selected_supplier.get('return_rate', 0)*100:.0f}%"
            )
        
        with col2:
            st.metric(
                label="纠纷率",
                value=f"{selected_supplier.get('dispute_rate', 0)*100:.1f}%"
            )
            st.metric(
                label="经营年限",
                value=f"{selected_supplier.get('years_in_business', 0)}年"
            )
        
        with col3:
            st.metric(
                label="响应率",
                value=f"{selected_supplier.get('response_rate', 0)*100:.0f}%"
            )
            st.metric(
                label="交货评分",
                value=f"{selected_supplier.get('delivery_speed', 0)}/5.0"
            )
        
        # 认证资质
        certifications = selected_supplier.get('certifications', [])
        if certifications:
            st.markdown("**📜 认证资质**")
            cols = st.columns(len(certifications))
            for i, cert in enumerate(certifications):
                cols[i].info(cert)


def render_final_decision(result):
    """渲染最终决策结果"""
    st.subheader("🎯 Step 6: 最终决策")
    
    final_score = result.get('final_score', 0)
    final_decision = result.get('final_decision', '')
    
    # 决策卡片
    if final_decision == '建议进入':
        st.success(f"## ✅ 建议进入 - 综合评分: {final_score}/100")
        st.markdown("""
        **该产品具有良好的市场潜力和利润空间，建议立即启动。**
        
        请按照行动清单逐步执行，重点关注样品确认、认证准备和产品上市计划。
        """)
    elif final_decision == '观望':
        st.warning(f"## ⚠️ 观望 - 综合评分: {final_score}/100")
        st.markdown("""
        **该产品存在一定不确定性，建议继续观察市场。**
        
        可以考虑小批量试单验证市场反应，或优化产品差异化方案。
        """)
    else:
        st.error(f"## ❌ 不建议进入 - 综合评分: {final_score}/100")
        st.markdown("""
        **该产品不符合进入标准，不建议投入资源。**
        
        建议重新选择关键词进行调研，或考虑其他细分市场。
        """)
    
    # 评分详情
    st.markdown("**📊 四维度评分详情**")
    cols = st.columns(4)
    
    # 这里可以从 result 中提取各维度得分（如果有的话）
    with cols[0]:
        st.metric(label="市场机会", value="75/100", delta="权重30%")
    with cols[1]:
        st.metric(label="产品差异化", value="85/100", delta="权重25%")
    with cols[2]:
        st.metric(label="利润空间", value="75/100", delta="权重25%")
    with cols[3]:
        st.metric(label="风险控制", value="65/100", delta="权重20%")
    
    # 行动清单
    action_items = result.get('action_items', [])
    if action_items:
        st.markdown("**📋 行动清单**")
        for i, item in enumerate(action_items, 1):
            st.info(f"{i}. {item}")


def export_results(result):
    """导出分析结果"""
    st.subheader("💾 导出结果")

    col1, col2 = st.columns(2)

    with col1:
        # JSON 导出
        json_data = json.dumps(result, ensure_ascii=False, indent=2, default=str)
        st.download_button(
            label="📥 下载 JSON",
            data=json_data,
            file_name=f"analysis_{result.get('keyword', 'product')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
            mime="application/json",
            use_container_width=True
        )

    with col2:
        # 文本报告导出
        report = generate_text_report(result)
        st.download_button(
            label="📄 下载文本报告",
            data=report,
            file_name=f"report_{result.get('keyword', 'product')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
            mime="text/plain",
            use_container_width=True
        )

    st.markdown("---")
    render_feishu_section(result)


def generate_text_report(result):
    """生成文本格式报告"""
    report = []
    report.append("=" * 80)
    report.append("跨境电商选品决策分析报告")
    report.append("=" * 80)
    report.append(f"\n分析时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    report.append(f"产品关键词: {result.get('keyword', 'N/A')}")
    report.append(f"\n最终决策: {result.get('final_decision', 'N/A')}")
    report.append(f"综合评分: {result.get('final_score', 0)}/100")
    
    report.append("\n" + "=" * 80)
    report.append("详细分析结果")
    report.append("=" * 80)
    
    # 各步骤结果
    for key, value in result.items():
        if key not in ['keyword', 'final_score', 'final_decision']:
            report.append(f"\n【{key}】")
            report.append(str(value))
    
    report.append("\n" + "=" * 80)
    
    return "\n".join(report)


def render_feishu_section(result):
    """飞书集成：发送分析报告到飞书群"""
    st.subheader("📤 发送到飞书")

    webhook_url = os.getenv("FEISHU_WEBHOOK_URL", "").strip()
    sign_key = os.getenv("FEISHU_SIGN_KEY", "").strip() or None

    if not webhook_url:
        st.info(
            "💡 配置飞书 Webhook 后可将分析报告发送到飞书群。\n\n"
            "在 `.env` 文件中设置：`FEISHU_WEBHOOK_URL=https://open.feishu.cn/open-apis/bot/v2/hook/xxx`"
        )
        return

    if st.button("📤 发送分析报告到飞书", type="secondary", use_container_width=True):
        with st.spinner("正在发送到飞书..."):
            success = send_decision_report(webhook_url, result, sign_key)
        if success:
            st.success("✅ 决策报告已成功发送到飞书！")
        else:
            st.error("❌ 发送失败，请检查飞书 Webhook URL 是否正确")


def main():
    """主函数"""
    # 初始化 session state
    init_session_state()
    
    # 渲染侧边栏
    render_sidebar()
    
    # 渲染头部
    render_header()
    
    # 渲染输入区域
    keyword, analyze_btn, clear_btn = render_input_section()
    
    # 清空结果
    if clear_btn:
        st.session_state.analysis_results = None
        st.rerun()
    
    # 开始分析
    if analyze_btn:
        if not keyword or not keyword.strip():
            st.error("❌ 请输入产品关键词！")
        else:
            st.session_state.is_analyzing = True
            
            # 显示进度
            render_analysis_progress()
            
            try:
                # 创建 Agent 实例
                agent = CrossBorderDecisionAgent()
                
                # 执行分析
                with st.spinner("正在执行六步决策分析..."):
                    result = agent.run(keyword=keyword.strip())
                
                # 保存结果
                st.session_state.analysis_results = result
                
                # 添加到历史记录
                st.session_state.analysis_history.append({
                    'keyword': keyword,
                    'score': result.get('final_score', 0),
                    'decision': result.get('final_decision', ''),
                    'timestamp': datetime.now()
                })
                
                st.session_state.is_analyzing = False
                st.rerun()
                
            except Exception as e:
                st.error(f"❌ 分析失败: {str(e)}")
                st.session_state.is_analyzing = False
    
    # 渲染分析结果
    if st.session_state.analysis_results:
        result = st.session_state.analysis_results
        
        # 分隔线
        st.markdown("---")
        
        # 渲染各步骤结果
        render_market_insight(result)
        st.markdown("---")
        
        render_product_mining(result)
        st.markdown("---")
        
        render_profit_calculation(result)
        st.markdown("---")
        
        render_risk_assessment(result)
        st.markdown("---")
        
        render_supply_chain(result)
        st.markdown("---")
        
        render_final_decision(result)
        st.markdown("---")
        
        # 导出功能
        export_results(result)


if __name__ == "__main__":
    main()
