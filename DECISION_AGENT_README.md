# 跨境电商选品决策 Agent

基于 LangGraph 构建的智能选品决策系统，通过六步工作流自动化分析产品可行性。

## 📋 功能特性

- ✅ **市场洞察**: 分析市场规模、竞争格局、新品表现
- ✅ **产品挖掘**: 识别用户痛点、规格缺口、差异化机会
- ✅ **利润测算**: 三档场景（保守/中性/乐观）利润分析
- ✅ **风险扫描**: 专利、合规、供应链、竞争风险全面评估
- ✅ **供应链匹配**: 智能筛选最优供应商
- ✅ **最终决策**: 综合评分 + 行动清单

## 🚀 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 基本使用

```python
from decision_agent import CrossBorderDecisionAgent

# 创建 Agent 实例
agent = CrossBorderDecisionAgent()

# 运行选品决策
result = agent.run(keyword="wireless earbuds")

# 查看结果
print(f"综合评分: {result['final_score']}")
print(f"最终决策: {result['final_decision']}")
print(f"行动清单: {result['action_items']}")
```

### 3. 运行测试

```bash
# 安装 pytest 后运行
pip install pytest
pytest tests/ -v
```

## 📊 State 状态定义

完整的状态字段说明：

```python
class ProductDecisionState(TypedDict):
    # 输入
    keyword: str
    
    # 第一步：市场洞察
    market_metrics: Dict[str, Any]
    market_score: int
    market_decision: str
    market_opportunities: List[str]
    market_risks: List[str]
    
    # 第二步：产品挖掘
    pain_points: Dict[str, float]
    spec_gap: Dict[str, Any]
    recommended_spec: Dict[str, Any]
    recommended_price: float
    differentiation: List[str]
    
    # 第三步：利润测算
    procurement_cost: float
    head_freight: float
    profit_scenarios: Dict[str, Dict[str, Any]]
    unit_margin: float
    profit_decision: str
    
    # 第四步：风险扫描
    risk_level: str
    risk_items: List[Dict[str, str]]
    avoidance_plan: Dict[str, Any]
    
    # 第五步：供应链匹配
    supplier_list: List[Dict[str, Any]]
    selected_supplier: Dict[str, Any]
    
    # 第六步：最终决策
    final_score: int
    final_decision: str
    action_items: List[str]
```

## 🔄 工作流架构

```
┌─────────────────┐
│  Market Insight  │ 市场洞察
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Product Mining  │ 产品挖掘
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│Profit Calculation│ 利润测算
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   Risk Scan     │ 风险扫描
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│Supply Chain Match│ 供应链匹配
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Final Decision  │ 最终决策
└─────────────────┘
```

## 🎯 决策逻辑

### 综合评分算法

```
final_score = (
    market_score × 0.25 +
    profit_score × 0.30 +
    risk_score × 0.25 +
    supply_score × 0.20
)
```

### 决策阈值

- **≥ 75分**: 建议进入
- **60-74分**: 观望
- **< 60分**: 不建议进入

### 提前终止条件

以下情况会提前终止流程：
- 市场决策为"拒绝"
- 利润决策为"拒绝"
- 风险等级为"高危"

### 飞书集成

将分析报告发送到飞书群：

```python
from feishu_bot import send_decision_report
from decision_agent import CrossBorderDecisionAgent
import os

agent = CrossBorderDecisionAgent()
result = agent.run(keyword="yoga mat")
webhook_url = os.getenv("FEISHU_WEBHOOK_URL")
send_decision_report(webhook_url, result)  # 发送飞书消息卡片
```

配置 `.env` 文件：
```env
FEISHU_WEBHOOK_URL=https://open.feishu.cn/open-apis/bot/v2/hook/xxx
```

### 提前终止条件

以下情况会提前终止流程：
- 市场决策为"拒绝"
- 利润决策为"拒绝"
- 风险等级为"高危"

## 🛠️ 扩展开发

### 替换真实数据源

当前代码使用模拟数据，实际使用时需要替换为真实API：

```python
def market_insight_node(state: ProductDecisionState):
    # TODO: 调用市场分析API
    # response = requests.post(API_URL, json={'keyword': state['keyword']})
    # state['market_metrics'] = response.json()
    return state
```

### 添加自定义节点

```python
def custom_node(state: ProductDecisionState):
    # 你的自定义逻辑
    return state

workflow.add_node('custom', custom_node)
workflow.add_edge('previous_node', 'custom')
workflow.add_edge('custom', 'next_node')
```

## 📝 注意事项

1. **API密钥**: 如需使用AI增强分析，请在 `.env` 文件中配置 `OPENAI_API_KEY`
2. **数据源**: 当前为演示版本，生产环境需接入真实数据源
3. **性能优化**: 大规模分析时建议使用异步处理和缓存机制

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

## 📄 许可证

MIT License
