# 跨境电商选品决策 Agent - 完整使用文档

## 📋 目录

- [项目概述](#项目概述)
- [核心功能](#核心功能)
- [技术架构](#技术架构)
- [环境准备](#环境准备)
- [快速开始](#快速开始)
- [六步决策工作流详解](#六步决策工作流详解)
- [API 使用指南](#api-使用指南)
- [配置说明](#配置说明)
- [测试与验证](#测试与验证)
- [常见问题](#常见问题)
- [扩展开发](#扩展开发)

---

## 项目概述

### 背景与价值

**跨境电商选品决策 Agent** 是一个基于 LangGraph 构建的智能化选品分析系统，旨在帮助跨境电商卖家通过数据驱动的方式，从海量产品中筛选出具有高市场潜力的商品。

该系统模拟专业选品专家的决策流程，通过六个关键步骤的综合分析，为每个产品提供量化的评分和明确的行动建议，大幅降低选品风险，提高成功率。

### 解决的核心问题

1. **选品效率低**：传统人工选品耗时长、维度单一
2. **决策主观性强**：缺乏量化标准，依赖个人经验
3. **风险控制不足**：忽视专利、合规等潜在风险
4. **利润测算不准**：未综合考虑各项成本和费用
5. **供应链匹配困难**：难以快速找到优质供应商

### 适用场景

- Amazon、eBay、Shopify 等跨境电商平台选品
- 新品开发与市场调研
- 产品线扩展规划
- 供应链优化与供应商评估

---

## 核心功能

### ✨ 主要特性

1. **六步智能决策工作流**
   - 市场洞察 → 产品挖掘 → 利润测算 → 风险扫描 → 供应链匹配 → 最终决策

2. **多维度综合评分**
   - 市场机会（25%）+ 利润空间（30%）+ 风险控制（25%）+ 供应链（20%）

3. **自动化数据分析**
   - 市场趋势分析、竞品差评挖掘、规格缺口识别

4. **智能风险评估**
   - 商标、专利、政策、供应链、竞争五维度风险扫描

5. **可执行行动清单**
   - 根据决策结果自动生成具体的行动计划

6. **模块化设计**
   - 每个节点独立可测试，易于扩展和维护

---

## 技术架构

### 技术栈

| 组件 | 技术选型 | 版本要求 |
|------|---------|---------|
| **工作流引擎** | LangGraph | >=0.2.0 |
| **AI 框架** | LangChain | >=0.1.0 |
| **LLM 集成** | LangChain-OpenAI | >=0.0.5 |
| **数据处理** | Pandas, NumPy | >=2.0.0, >=1.24.0 |
| **Web 界面** | Streamlit (可选) | >=1.28.0 |
| **数据验证** | Pydantic | >=2.0.0 |
| **重试机制** | Tenacity | >=8.2.0 |
| **环境管理** | python-dotenv | >=1.0.0 |

### 系统架构图

```
┌─────────────────────────────────────────────┐
│          用户输入 (keyword)                  │
└──────────────┬──────────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────────┐
│     Step 1: 市场洞察节点                     │
│  • 市场规模分析                              │
│  • 竞争格局评估                              │
│  • 价格带分布                                │
│  输出: market_score, market_decision        │
└──────────────┬──────────────────────────────┘
               │ (market_decision == "通过")
               ▼
┌─────────────────────────────────────────────┐
│     Step 2: 产品挖掘节点                     │
│  • 差评痛点分析                              │
│  • 规格缺口识别                              │
│  • 差异化卖点提炼                            │
│  输出: recommended_spec, differentiation    │
└──────────────┬──────────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────────┐
│     Step 3: 利润测算节点                     │
│  • 采购成本估算                              │
│  • 三档场景模拟(保守/中性/乐观)              │
│  • 盈亏平衡分析                              │
│  输出: profit_scenarios, unit_margin        │
└──────────────┬──────────────────────────────┘
               │ (profit_decision != "拒绝")
               ▼
┌─────────────────────────────────────────────┐
│     Step 4: 风险扫描节点                     │
│  • 商标侵权检查                              │
│  • 专利风险评估                              │
│  • 政策合规审查                              │
│  • 供应链风险分析                            │
│  输出: risk_level, avoidance_plan           │
└──────────────┬──────────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────────┐
│     Step 5: 供应链匹配节点                   │
│  • 1688供应商搜索                            │
│  • 六维度评分系统                            │
│  • 最优供应商选择                            │
│  输出: supplier_list, selected_supplier     │
└──────────────┬──────────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────────┐
│     Step 6: 最终决策节点                     │
│  • 四维度综合评分                            │
│  • 决策阈值判断                              │
│  • 行动清单生成                              │
│  输出: final_score, final_decision,         │
│        action_items                          │
└──────────────┬──────────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────────┐
│         输出完整决策报告                      │
└─────────────────────────────────────────────┘
```

### 核心模块

```
langgraph.xuanpin/
├── decision_agent.py          # 核心决策引擎（六步工作流）
├── feishu_bot.py              # 飞书机器人集成模块
├── config.yaml                # 业务配置（评分阈值、mock数据等）
├── config_manager.py          # 配置文件读取工具
├── app.py                     # Streamlit Web 界面
├── demo_feishu.py             # 飞书集成演示脚本
├── tests/
│   ├── conftest.py            # 共享测试夹具和状态工厂
│   ├── test_nodes.py          # 六步节点单元测试（pytest）
│   └── test_utils.py          # 测试工具函数
├── requirements.txt           # 依赖包清单
├── USER_GUIDE.md              # 完整使用文档
├── WEB_INTERFACE_GUIDE.md     # Web 界面使用指南
└── DECISION_AGENT_README.md   # 快速入门文档
```

---

## 环境准备

### 系统要求

- **操作系统**: Windows 10/11, macOS, Linux
- **Python 版本**: 3.8 或更高版本
- **内存**: 至少 4GB RAM
- **磁盘空间**: 至少 500MB 可用空间

### 安装步骤

#### 方式一：使用批处理脚本（推荐 Windows 用户）

```bash
# 1. 双击运行安装脚本
install_decision_agent.bat

# 2. 等待虚拟环境创建和依赖安装完成
```

#### 方式二：手动安装

```bash
# 1. 创建虚拟环境
python -m venv .venv

# 2. 激活虚拟环境
# Windows:
.venv\Scripts\activate
# Linux/Mac:
source .venv/bin/activate

# 3. 安装依赖包
pip install -r requirements.txt

# 4. 验证安装
python -c "import langgraph; print('LangGraph version:', langgraph.__version__)"
```

### 环境变量配置（可选）

如需使用 OpenAI API 增强分析功能，创建 `.env` 文件：

```env
OPENAI_API_KEY=your_api_key_here
LANGCHAIN_TRACING_V2=true
LANGCHAIN_API_KEY=your_langchain_key

# 飞书自定义机器人 Webhook（在飞书群中添加机器人后获取）
FEISHU_WEBHOOK_URL=https://open.feishu.cn/open-apis/bot/v2/hook/your_webhook_key
```

---

## 快速开始

### 基础使用示例

```python
from decision_agent import CrossBorderDecisionAgent

# 1. 创建 Agent 实例
agent = CrossBorderDecisionAgent()

# 2. 执行选品分析
result = agent.run(keyword="yoga mat")

# 3. 查看结果
print(f"综合评分: {result['final_score']}/100")
print(f"最终决策: {result['final_decision']}")
print(f"\n行动清单:")
for i, item in enumerate(result['action_items'], 1):
    print(f"  {i}. {item}")
```

### 完整工作流程

```python
from decision_agent import CrossBorderDecisionAgent

# 初始化 Agent
agent = CrossBorderDecisionAgent()

# 执行分析
keyword = "wireless earbuds"
print(f"🔍 开始分析产品: {keyword}\n")

result = agent.run(keyword=keyword)

# 输出详细报告
print("=" * 80)
print("📊 选品分析报告")
print("=" * 80)

# 市场洞察
print(f"\n1️⃣  市场评分: {result['market_score']}/100")
print(f"   月销量: {result['market_metrics']['monthly_sales']:,}")
print(f"   头部集中度: {result['market_metrics']['top3_concentration']*100:.0f}%")

# 产品差异化
print(f"\n2️⃣  差异化卖点: {len(result['differentiation'])}个")
for dp in result['differentiation']:
    print(f"   • {dp}")

# 利润分析
print(f"\n3️⃣  利润分析:")
print(f"   建议售价: ${result['recommended_price']}")
print(f"   毛利率: {result['unit_margin']*100:.1f}%")

# 风险评估
print(f"\n4️⃣  风险等级: {result['risk_level']}")
print(f"   风险项: {len(result['risk_items'])}个")

# 供应链
print(f"\n5️⃣  选中供应商: {result['selected_supplier']['name']}")
print(f"   采购价: ¥{result['selected_supplier']['price']}/件")

# 最终决策
print(f"\n6️⃣  最终决策:")
print(f"   综合评分: {result['final_score']}/100")
print(f"   决策结果: {result['final_decision']}")
print(f"\n   行动清单 ({len(result['action_items'])}项):")
for i, item in enumerate(result['action_items'], 1):
    print(f"      {i}. {item}")
```

### 批量分析多个产品

```python
from decision_agent import CrossBorderDecisionAgent

agent = CrossBorderDecisionAgent()

keywords = ["yoga mat", "resistance bands", "foam roller"]
results = []

for keyword in keywords:
    print(f"\n{'='*80}")
    print(f"分析产品: {keyword}")
    print('='*80)
    
    result = agent.run(keyword=keyword)
    results.append({
        'keyword': keyword,
        'score': result['final_score'],
        'decision': result['final_decision']
    })

# 汇总结果
print("\n\n" + "="*80)
print("📊 批量分析汇总")
print("="*80)
print(f"{'产品':<20} {'评分':<10} {'决策':<15}")
print("-"*80)
for r in results:
    print(f"{r['keyword']:<20} {r['score']:<10} {r['decision']:<15}")
```

---

## 六步决策工作流详解

### Step 1: 市场洞察节点 (market_insight_node)

**功能**: 评估目标市场的整体吸引力和进入可行性

**输入**: 
- `keyword`: 产品关键词

**输出**:
- `market_score`: 市场评分（0-100）
- `market_decision`: 市场决策（通过/拒绝）
- `market_metrics`: 市场指标字典
  - `monthly_sales`: 月销量
  - `top3_concentration`: TOP3品牌集中度
  - `new_product_rate`: 新品渗透率
  - `price_distribution`: 价格带分布
  - `brand_count`: 品牌数量

**评分算法**:
```python
# 满分100分
月销量得分 (30分):
  >30,000: 30分
  20,000-30,000: 25分
  10,000-20,000: 20分
  <10,000: 10分

头部集中度得分 (25分):
  <30%: 25分 (竞争分散)
  30%-40%: 20分
  40%-50%: 15分
  >50%: 5分 (竞争激烈)

新品渗透率得分 (25分):
  >20%: 25分 (市场活跃)
  10%-20%: 15分
  5%-10%: 10分
  <5%: 5分 (市场固化)

品牌数量得分 (20分):
  >5个: 20分 (竞争充分)
  3-5个: 15分
  1-2个: 10分
  0个: 5分
```

**决策规则**:
- 总分 ≥ 60: ✅ 通过
- 总分 < 60: ❌ 拒绝（终止流程）

**示例输出**:
```
📊 [Step 1] 正在分析市场...

   月销量: 35,000 → 30/30分 ✅
   头部集中度: 52% → 5/25分 ⚠️
   新品渗透率: 12% → 15/25分 ✅
   品牌数量: 8个 → 20/20分 ✅
   
   总分: 70/100 → ✅ 通过
```

---

### Step 2: 产品挖掘节点 (product_mining_node)

**功能**: 分析用户痛点，识别市场缺口，提炼差异化卖点

**输入**:
- `keyword`: 产品关键词（从上一步获取）

**输出**:
- `pain_points`: 痛点字典 {"痛点描述": 占比}
- `spec_gap`: 规格缺口字典 {"规格": 市场份额}
- `recommended_spec`: 推荐规格字典
- `recommended_price`: 建议售价（美元）
- `differentiation`: 差异化卖点列表

**业务逻辑**:

1. **差评痛点分析**
   - 爬取竞品差评，提取高频痛点
   - 计算各痛点占比

2. **规格缺口识别**
   - 统计各规格的市场份额
   - 识别"高痛点 + 低份额"的机会点

3. **推荐规格生成**
   - 基于痛点和缺口生成最优规格组合

4. **智能定价策略**
   - 分析价格带分布
   - 避开红海区间，选择有利润空间的价位

5. **差异化卖点提炼**
   - 针对核心痛点提出解决方案
   - 低成本高感知的增值策略

**示例输出**:
```
🔍 [Step 2] 正在挖掘产品机会...

   📊 差评痛点分析:
      厚度不够: 62% ██████████████████
      容易卷边: 45% █████████████
      有异味: 38% ███████████
      防滑差: 31% █████████

   🔎 规格缺口识别:
      ✅ 发现规格缺口: 12mm 厚度
         - 市场份额仅: 8%
         - 但'厚度不够'痛点占比: 62%

   💰 建议售价: $29.99
      策略: 中高端定位，避开$15-25红海

   🎯 差异化卖点 (4个):
      1. 12mm超厚设计（解决'厚度不够'痛点，62%用户关注）
      2. 无味环保TPE材料（解决'有异味'痛点，38%用户关注）
      3. 赠送收纳带（解决收纳痛点，成本$0.8）
      4. 通过SGS环保认证，安全无毒
```

---

### Step 3: 利润测算节点 (profit_calculation_node)

**功能**: 全面测算产品利润，评估盈利可行性

**输入**:
- `recommended_price`: 建议售价
- `recommended_spec`: 推荐规格

**输出**:
- `procurement_cost`: 采购成本（人民币）
- `head_freight`: 头程运费（美元/件）
- `profit_scenarios`: 三档场景利润字典
- `unit_margin`: 中性场景毛利率
- `profit_decision`: 利润决策（通过/边缘/拒绝）

**利润计算公式**:

```python
# 收入项
净售价 = 售价 × (1 - 折扣率)

# 成本项
采购成本(USD) = procurement_cost / 汇率
头程运费 = head_freight
平台佣金 = 净售价 × 15%
FBA费用 = 固定费率（根据尺寸重量）
广告费用 = 净售价 × ad_ratio
退货成本 = 净售价 × return_rate

总成本 = 采购 + 运费 + 佣金 + FBA + 广告 + 退货
毛利润 = 净售价 - 总成本
毛利率 = 毛利润 / 净售价
ROI = 毛利润 / (采购成本 + 头程运费)
```

**三档场景配置**:

| 场景 | 广告占比 | 退货率 | 折扣率 | 用途 |
|------|---------|--------|--------|------|
| 🔴 保守 | 20% | 8% | 10% | 验证抗风险能力 |
| 🟡 中性 | 15% | 5% | 5% | 主要决策依据 |
| 🟢 乐观 | 10% | 3% | 0% | 评估增长潜力 |

**决策规则**:
- 中性毛利率 ≥ 20%: ✅ 通过
- 中性毛利率 15%-20%: ⚠️ 边缘
- 中性毛利率 < 15%: ❌ 拒绝

**示例输出**:
```
💰 [Step 3] 正在测算利润...

   📦 产品规格: 12mm
   💵 建议售价: $29.99

   🏭 采购成本: ¥16.5 ($2.26)
   🚢 头程运费: $1.20/件 (海运)

   📊 三档场景利润分析:

   🔹 保守场景:
      广告占比: 20% | 退货率: 8% | 折扣: 10%
      净售价: $26.99
      总成本: $19.82
      ✅ 毛利润: $7.17
      📈 毛利率: 26.6%
      💹 ROI: 207.2%

   🔹 中性场景:
      广告占比: 15% | 退货率: 5% | 折扣: 5%
      净售价: $28.49
      总成本: $18.50
      ✅ 毛利润: $9.99
      📈 毛利率: 35.1%
      💹 ROI: 288.7%

   🔹 乐观场景:
      广告占比: 10% | 退货率: 3% | 折扣: 0%
      净售价: $29.99
      总成本: $17.20
      ✅ 毛利润: $12.79
      📈 毛利率: 42.6%
      💹 ROI: 369.8%

   ✅ 利润决策: 通过
      中性场景毛利率: 35.1%
      利润空间充足
```

---

### Step 4: 风险扫描节点 (risk_assessment_node)

**功能**: 全面扫描各类风险，生成规避方案

**输入**:
- `keyword`: 产品关键词
- `recommended_spec`: 推荐规格

**输出**:
- `risk_level`: 风险等级（高危/中危/低危）
- `risk_items`: 风险项列表
- `avoidance_plan`: 规避方案字典

**五维度风险评估**:

1. **商标检查**
   - 检测关键词是否包含已注册商标
   - 风险级别: high

2. **专利检查**
   - 查询USPTO专利数据库
   - 计算相似度: ≥70%高危, 40-70%中危, <40%低危

3. **政策合规**
   - 检查是否属于受限类目
   - 识别所需认证（SGS、CPSIA、FCC等）

4. **供应链风险**
   - 特殊材质供应稳定性
   - 特殊工艺开模成本

5. **市场竞争风险**
   - 头部集中度评估
   - 价格战风险分析

**风险等级判断**:
```python
if critical_count > 0 or (high_count > 0 and not avoidance_plan):
    risk_level = "高危"
elif high_count > 0 and avoidance_plan:
    risk_level = "中危"  # 可规避的高危降为中危
elif medium_count > 0:
    risk_level = "中危"
else:
    risk_level = "低危"
```

**示例输出**:
```
⚠️  [Step 4] 正在扫描风险...

   🔍 [2.1] 商标检查...
      ✅ 无商标风险

   🔍 [2.2] 专利检查...
      ⚠️  高危专利: US D912,345 S (相似度75%)
      ℹ️  中危专利: US 10,123,456 B2 (相似度45%)

   🔍 [2.3] 政策合规检查...
      ℹ️  需要认证: SGS环保认证, CPSIA认证

   🔍 [2.4] 供应链风险评估...
      ⚠️  生产工艺: 12mm超厚需要特殊模具

   🔍 [2.5] 市场竞争风险评估...
      ℹ️  竞争中等: 头部集中度52%

   📊 综合风险评估...
      严重风险: 0个
      高危风险: 1个
      中危风险: 2个
      低危风险: 2个

   🎯 风险等级: 中危
      ⚠️  存在可控风险，需执行规避方案

   🛡️  规避方案:
      • 专利规避: 将圆角边缘改为直角边缘
      • 认证准备: 预留2-3周时间和$1000-1500预算
      • 供应链准备: 预算$2000-3000开模费用
```

---

### Step 5: 供应链匹配节点 (supplier_matching_node)

**功能**: 寻找并评估潜在供应商，选择最优合作伙伴

**输入**:
- `recommended_spec`: 推荐规格

**输出**:
- `supplier_list`: 供应商列表（2-3家）
- `selected_supplier`: 选中的最佳供应商

**六维度评分系统**（满分100分）:

| 维度 | 权重 | 评分标准 |
|------|------|---------|
| **供应商类型** | 25分 | 源头工厂25分，贸易商15分 |
| **回头率** | 25分 | ≥85%:25分, 70-85%:18分, 50-70%:10分, <50%:5分 |
| **纠纷率** | 20分 | ≤1%:20分, 1-2%:15分, 2-5%:8分, >5%:3分 |
| **经营年限** | 15分 | ≥8年:15分, 5-8年:10分, 3-5年:6分, <3年:3分 |
| **响应速度** | 10分 | ≥98%:10分, 95-98%:7分, <95%:4分 |
| **交货速度** | 5分 | 基于平台评分(1-5分) |

**选择逻辑**:
- 按综合评分从高到低排序
- 选择评分最高的供应商
- 同分时优先选择源头工厂

**示例输出**:
```
🏭 [Step 5] 正在匹配供应链...

   📊 开始供应商评分...

   1. 义乌XX运动用品厂 (源头工厂)
      综合评分: 92/100
      • 供应商类型: 25/25 - 源头工厂，无中间商
      • 回头率: 25/25 - 回头率85%，客户忠诚度高
      • 纠纷率: 20/20 - 纠纷率0.5%，非常低
      • 经营年限: 10/15 - 经营7年，经验适中
      • 响应速度: 10/10 - 响应率98%，非常快
      • 交货速度: 4/5 - 交货评分4.7/5.0

   2. 广州YY贸易公司 (贸易商)
      综合评分: 68/100
      ...

   3. 东莞ZZ实业制造厂 (源头工厂)
      综合评分: 96/100 ← 选中
      ...

   🏆 选择最佳供应商...
   ✅ 选中供应商: 东莞ZZ实业制造厂
      综合评分: 96/100
      单价: ¥17.2
      MOQ: 300件
      回头率: 91%
      纠纷率: 0.3%

   💡 采购建议:
      • 首次订单数量: 300件 (按MOQ)
      • 预计采购成本: ¥5,160
      • 建议备货周期: 30-45天 (含生产+海运)
```

---

### Step 6: 最终决策节点 (final_decision_node)

**功能**: 综合所有维度分析，给出最终决策和行动清单

**输入**: 前面所有步骤的输出

**输出**:
- `final_score`: 综合评分（0-100）
- `final_decision`: 最终决策（建议进入/观望/不建议进入）
- `action_items`: 行动清单列表

**四维度综合评分**（权重从 `config.yaml` 读取）：

```python
final_score = (
    market_score × 0.25 +              # 市场机会
    profit_score × 0.30 +              # 利润空间
    risk_score × 0.25 +                # 风险控制
    supply_score × 0.20                # 供应链
)
```

**各维度评分标准**：

1. **市场机会得分** (权重25%)
   - 直接使用 Step 1 的 market_score（0-100）

2. **利润空间得分** (权重30%)
   - `profit_score = min(int(unit_margin × 200), 100)`
   - 例如毛利率 36.2% → 得分 72

3. **风险控制得分** (权重25%)
   - 低危: 90分
   - 中危: 70分
   - 高危: 40分

4. **供应链得分** (权重20%)
   - 使用选中供应商的综合评分（0-100）
   - 无供应商时默认 70 分

**决策阈值**：
- **≥ 75 分**：✅ 建议进入
- **60-74 分**：⚠️ 观望
- **< 60 分**：❌ 不建议进入

**行动清单生成**:

**建议进入时**:
- 📦 产品设计规格
- 🛡️ 专利规避方案
- 🏭 供应商信息
- 💰 采购价格和MOQ
- 📋 首批订单计划
- 💵 定价策略
- 📅 时间规划
- 📢 营销准备
- 📜 认证准备

**观望时**:
- 🔍 监控市场动态
- 💡 优化差异化方案
- 🏭 寻找更优供应商
- 📊 等待有利时机
- 🧪 小批量试单

**不建议进入时**:
- ❌ 放弃当前方向
- 🔄 重新选择关键词
- 📈 考虑其他品类
- 💡 总结经验

**示例输出**:
```
✅ [Step 6] 正在生成最终决策...

================================================================================
🎯 最终决策报告
================================================================================

📦 产品规格总结:
   关键词: yoga mat
   具体规格:
      • thickness: 12mm
      • size: 80x180cm

💰 定价策略:
   建议售价: $29.99
   预期毛利率: 28.0%

🎨 核心差异化卖点:
   1. 12mm超厚设计
   2. 无味环保材料

🏭 供应链方案:
   供应商: XX运动用品厂
   MOQ: 500件
   综合评分: 85/100

⚠️  风险评估:
   风险等级: 低危

================================================================================
🎯 最终决策: 建议进入
   综合评分: 84/100

✅ 决策建议:
   该产品具有良好的市场潜力和利润空间，建议立即启动。

📋 行动清单 (6项):
   1. 联系供应商 XX运动用品厂 获取样品
   2. 启动专利FTO分析
   3. 准备FCC和CE认证材料
   4. 制定首批订单计划（建议MOQ: 500）
   5. 设计产品包装和Listing页面
   6. 制定营销推广计划

================================================================================
✨ 选品决策分析完成！
================================================================================
```

---

## API 使用指南

### CrossBorderDecisionAgent 类

#### 初始化

```python
from decision_agent import CrossBorderDecisionAgent

# 基本初始化（配置从 config.yaml 读取）
agent = CrossBorderDecisionAgent()
```

#### 主要方法

##### run(keyword: str) -> ProductDecisionState

执行完整的六步决策工作流。

**参数**:
- `keyword` (str): 产品关键词，如 "yoga mat", "wireless earbuds"

**返回**:
- `ProductDecisionState`: 包含所有分析结果的字典

**示例**:
```python
result = agent.run(keyword="resistance bands")
print(f"评分: {result['final_score']}")
print(f"决策: {result['final_decision']}")
```

如需分步执行（调试用），可直接调用各节点函数：
```python
from decision_agent import (
    market_insight_node, product_mining_node, profit_calculation_node,
    risk_assessment_node, supplier_matching_node, final_decision_node,
)

state = {"keyword": "yoga mat"}
state = market_insight_node(state)
state = product_mining_node(state)
state = profit_calculation_node(state)
state = risk_assessment_node(state)
state = supplier_matching_node(state)
state = final_decision_node(state)
```
```

### ProductDecisionState 数据结构

```python
from typing import TypedDict, List, Dict, Any, Optional

class ProductDecisionState(TypedDict):
    # 输入
    keyword: str
    
    # Step 1: 市场洞察
    market_metrics: Dict[str, Any]
    market_score: int
    market_decision: str
    market_opportunities: List[str]
    market_risks: List[str]
    
    # Step 2: 产品挖掘
    pain_points: Dict[str, float]
    spec_gap: Dict[str, float]
    recommended_spec: Dict[str, str]
    recommended_price: float
    differentiation: List[str]
    
    # Step 3: 利润测算
    procurement_cost: float
    head_freight: float
    profit_scenarios: Dict[str, Dict[str, float]]
    unit_margin: float
    profit_decision: str
    
    # Step 4: 风险扫描
    risk_level: str
    risk_items: List[Dict[str, str]]
    avoidance_plan: Dict[str, str]
    
    # Step 5: 供应链匹配
    supplier_list: List[Dict[str, Any]]
    selected_supplier: Dict[str, Any]
    
    # Step 6: 最终决策
    final_score: int
    final_decision: str
    action_items: List[str]
```

---

## 配置说明

### 业务参数配置

所有业务参数统一在 `config.yaml` 中配置，无需修改代码：

```yaml
# 汇率配置
general:
  exchange_rate: 7.3  # CNY/USD

# 市场洞察（评分阈值、mock数据）
market_insight:
  passing_score: 60
  mock_data:
    monthly_sales: 35000
    top3_concentration: 0.52
    ...

# 利润测算（场景参数、费用）
profit_calculation:
  scenarios:
    conservative: {ad_ratio: 0.20, return_rate: 0.08, discount_rate: 0.10}
    neutral:      {ad_ratio: 0.15, return_rate: 0.05, discount_rate: 0.05}
    optimistic:   {ad_ratio: 0.10, return_rate: 0.03, discount_rate: 0.00}
  profit_decision:
    passing_threshold: 0.20
    edge_threshold: 0.15

# 飞书集成
feishu:
  enabled: true
  send_detailed_report: true
  auto_send: false
```

### Mock 数据配置

目前系统使用 Mock 数据进行演示，要接入真实数据源，需要修改以下节点：

1. **市场洞察节点**: 接入 Amazon API 或第三方数据服务
2. **产品挖掘节点**: 接入评论爬虫或评论分析API
3. **利润测算节点**: 接入实时汇率API和物流报价
4. **风险扫描节点**: 接入USPTO专利数据库API
5. **供应链匹配节点**: 接入1688开放平台API

---

## 测试与验证

### 运行单元测试

项目使用 [pytest](https://docs.pytest.org/) 进行单元测试，测试文件统一放在 `tests/` 目录下。

```bash
# 安装 pytest
pip install pytest

# 运行全部测试
pytest tests/ -v

# 运行单个测试类
pytest tests/test_nodes.py -v

# 运行指定测试
pytest tests/test_nodes.py::TestMarketInsight -v
```

### 测试覆盖

```bash
tests/test_nodes.py ....................                          [100%]
```

共 **18 个测试用例**，覆盖全部六个决策节点：

| 节点 | 测试类 | 用例数 | 验证内容 |
|------|--------|--------|---------|
| Step 1 市场洞察 | TestMarketInsight | 2 | 评分通过逻辑、输出字段完整性 |
| Step 2 产品挖掘 | TestProductMining | 2 | 痛点分析、差异化卖点生成 |
| Step 3 利润测算 | TestProfitCalculation | 4 | 三档场景、毛利率计算、参数化决策判断 |
| Step 4 风险扫描 | TestRiskAssessment | 3 | 风险等级、商标风险检测（含参数化） |
| Step 5 供应链匹配 | TestSupplierMatching | 3 | 供应商评分、最优选择、评分维度完整性 |
| Step 6 最终决策 | TestFinalDecision | 4 | 高/中/低分三种决策、行动项内容 |

### 飞书集成验证

```bash
# 确保已配置 .env 中的 FEISHU_WEBHOOK_URL
python demo_feishu.py
```

脚本会检测 Webhook 是否配置，未配置时会给出提示。选择模式 2 可发送预置测试报告验证飞书连通性。

### 预期测试结果

所有测试通过时应看到：
```
18 passed in 0.38s
```

---

## 常见问题

### Q1: 如何修改评分权重？

**A**: 在 `config.yaml` 中修改权重配置：

```yaml
final_decision:
  weights:
    market: 0.25      # 市场机会权重
    profit: 0.30      # 利润空间权重
    risk: 0.25        # 风险控制权重
    supply: 0.20      # 供应链权重
```

确保四个权重之和等于 1.0。修改后无需改动代码。

### Q2: 如何调整决策阈值？

**A**: 在 `config.yaml` 中修改阈值：

```yaml
# 市场洞察通过阈值（market_insight.passing_score）
# 利润测算阈值（profit_calculation.profit_decision）
# 最终决策阈值（final_decision.decision_thresholds）
final_decision:
  decision_thresholds:
    recommend: 75       # >= 75 建议进入
    wait: 60            # >= 60 观望（否则不建议进入）
```

### Q3: 如何接入真实数据源？

**A**: 替换各节点中的 Mock 数据部分：

```python
# 示例：接入真实市场数据
def market_insight_node(state):
    # 替换这部分
    # market_data = mock_market_data(keyword)
    
    # 改为真实API调用
    market_data = call_amazon_api(keyword)
    
    # 后续处理逻辑保持不变
    ...
```

### Q4: 如何添加新的评估维度？

**A**: 

1. 在 `ProductDecisionState` 中添加新字段
2. 创建新的节点函数
3. 在工作流图中添加新节点
4. 在 `final_decision_node` 中纳入评分体系

```python
# 1. 添加状态字段
class ProductDecisionState(TypedDict):
    # ... 现有字段
    new_dimension_score: int

# 2. 创建新节点
def new_dimension_node(state: ProductDecisionState) -> ProductDecisionState:
    # 实现逻辑
    state['new_dimension_score'] = calculate_score(...)
    return state

# 3. 添加到工作流
workflow.add_node("new_dimension", new_dimension_node)
workflow.add_edge("previous_step", "new_dimension")
workflow.add_edge("new_dimension", "next_step")

# 4. 纳入最终评分
final_score = (
    market_score * 0.25 +
    new_dimension_score * 0.05 +  # 新增维度，占5%
    ...
)
```

### Q5: 如何处理中文编码问题？

**A**: 确保文件保存为 UTF-8 编码：

```python
# 读取文件时指定编码
with open('file.txt', 'r', encoding='utf-8') as f:
    content = f.read()

# 写入文件时指定编码
with open('file.txt', 'w', encoding='utf-8') as f:
    f.write(content)
```

### Q6: 性能优化建议？

**A**:

1. **缓存机制**: 对相同的 keyword 缓存分析结果
2. **并行处理**: 批量分析时使用多线程/异步
3. **延迟加载**: 按需加载大型数据集
4. **数据库存储**: 将历史分析结果存入数据库

```python
# 示例：简单缓存
from functools import lru_cache

@lru_cache(maxsize=100)
def analyze_product(keyword: str):
    return agent.run(keyword=keyword)
```

---

## 扩展开发

### 添加新的市场分析维度

```python
def seasonality_analysis_node(state: ProductDecisionState) -> ProductDecisionState:
    """季节性分析节点"""
    keyword = state['keyword']
    
    # TODO: 接入Google Trends API
    seasonality_score = calculate_seasonality(keyword)
    
    state['seasonality_score'] = seasonality_score
    state['best_launch_time'] = determine_launch_time(seasonality_score)
    
    return state

# 添加到工作流
workflow.add_node("seasonality_analysis", seasonality_analysis_node)
workflow.add_edge("market_insight", "seasonality_analysis")
workflow.add_edge("seasonality_analysis", "product_mining")
```

### 自定义评分算法

```python
def custom_scoring_node(state: ProductDecisionState) -> ProductDecisionState:
    """自定义评分节点"""
    
    # 你的评分逻辑
    score = 0
    
    # 维度1: 市场需求
    score += state['market_score'] * 0.3
    
    # 维度2: 竞争强度（自定义）
    competition_intensity = calculate_competition(state)
    score += competition_intensity * 0.2
    
    # 维度3: 进入壁垒
    barrier_score = assess_barriers(state)
    score += barrier_score * 0.2
    
    # ... 更多维度
    
    state['custom_score'] = int(score)
    
    return state
```

### 集成机器学习模型

```python
import joblib
from sklearn.ensemble import RandomForestClassifier

# 加载预训练模型
model = joblib.load('success_prediction_model.pkl')

def ml_prediction_node(state: ProductDecisionState) -> ProductDecisionState:
    """机器学习预测节点"""
    
    # 提取特征
    features = extract_features(state)
    
    # 预测成功概率
    success_prob = model.predict_proba([features])[0][1]
    
    state['ml_success_probability'] = success_prob
    state['ml_recommendation'] = "建议进入" if success_prob > 0.7 else "谨慎考虑"
    
    return state
```

### Web 界面扩展

使用 Streamlit 构建交互式界面：

```python
import streamlit as st
from decision_agent import CrossBorderDecisionAgent

st.title("🚀 跨境电商选品决策系统")

# 用户输入
keyword = st.text_input("请输入产品关键词:", "yoga mat")

if st.button("开始分析"):
    with st.spinner("正在分析..."):
        agent = CrossBorderDecisionAgent()
        result = agent.run(keyword=keyword)
    
    # 展示结果
    st.header("📊 分析结果")
    
    col1, col2, col3 = st.columns(3)
    col1.metric("综合评分", f"{result['final_score']}/100")
    col2.metric("最终决策", result['final_decision'])
    col3.metric("风险等级", result['risk_level'])
    
    # 行动清单
    st.subheader("📋 行动清单")
    for item in result['action_items']:
        st.write(f"- {item}")
```

---

## 最佳实践

### 1. 关键词选择技巧

- **具体化**: 使用 "12mm yoga mat" 而非 "yoga mat"
- **长尾词**: 选择搜索量适中、竞争较小的长尾关键词
- **多语言**: 考虑目标市场的本地语言关键词

### 2. 数据验证

- **交叉验证**: 使用多个数据源验证市场数据
- **时效性**: 确保使用最近3-6个月的数据
- **样本量**: 确保有足够的竞品数据支撑分析

### 3. 风险管理

- **专利检索**: 务必进行全面的专利检索
- **小规模试错**: 先小批量测试，验证市场反应
- **多元化**: 不要把所有资源投入单一产品

### 4. 持续优化

- **A/B测试**: 测试不同的产品规格和定价
- **反馈循环**: 收集销售数据，优化评分算法
- **定期复盘**: 每月回顾选品决策的准确性

---

## 📤 飞书集成

系统支持将选品决策报告发送到飞书群，便于团队协作和实时通知。

### 配置方式

1. 在飞书群中添加「自定义机器人」
2. 复制 Webhook URL（格式：`https://open.feishu.cn/open-apis/bot/v2/hook/xxx`）
3. 粘贴到 `.env` 文件中：
   ```env
   FEISHU_WEBHOOK_URL=https://open.feishu.cn/open-apis/bot/v2/hook/your_webhook_key
   ```

### 使用方法

**通过代码发送**：
```python
from feishu_bot import send_decision_report
from decision_agent import CrossBorderDecisionAgent
import os

agent = CrossBorderDecisionAgent()
result = agent.run(keyword="yoga mat")

webhook_url = os.getenv("FEISHU_WEBHOOK_URL")
send_decision_report(webhook_url, result)
```

**通过 Web 界面**：
在 Streamlit 界面中完成分析后，点击「📤 发送分析报告到飞书」按钮。

**通过演示脚本验证**：
```bash
python demo_feishu.py
```

### 消息格式

- **详细报告**：发送飞书消息卡片，包含评分、市场洞察、利润测算、风险扫描、供应链和行动清单六大模块
- **简化通知**：纯文本消息，用于快速通知
- **颜色编码**：建议进入=绿色，观望=黄色，不建议进入=红色

---

## 技术支持

### 获取帮助

- **文档**: 查看 `DECISION_AGENT_README.md` 获取详细技术文档
- **Issue**: 在 GitHub 提交问题
- **邮件**: 联系技术支持团队

### 贡献代码

欢迎提交 Pull Request 改进项目：

1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启 Pull Request

### 许可证

本项目采用 MIT 许可证 - 详见 [LICENSE](LICENSE) 文件

---

## 更新日志

### v1.1.0 (2026-04-24)
- ✨ **飞书集成**: 新增 `feishu_bot.py`，支持将决策报告发送到飞书群
- ✨ **飞书消息卡片**: 格式化展示六大模块分析结果，颜色编码决策结果
- 🔧 **测试重构**: 合并为 `tests/test_nodes.py`，18 个 pytest 测试覆盖全部节点
- 🔧 **配置统一**: 所有业务参数移至 `config.yaml`，无需修改代码
- 📝 **文档更新**: 修正评分权重、决策阈值与实际代码不一致的问题

### v1.0.0 (2024-01-15)
- ✨ 初始版本发布
- ✅ 实现六步决策工作流
- ✅ 完整的测试覆盖
- ✅ 详细的文档说明

### 待办事项
- [ ] 接入真实数据源（Amazon API、1688 API）
- [ ] 添加机器学习预测模型
- [ ] 扩展飞书机器人支持交互式命令（通过关键词触发分析）
- [ ] 支持多语言（英文、日文、德文等）

---

## 致谢

感谢以下开源项目的支持：
- [LangGraph](https://github.com/langchain-ai/langgraph) - 工作流引擎
- [LangChain](https://github.com/langchain-ai/langchain) - AI 应用框架
- [Streamlit](https://streamlit.io/) - Web 界面框架
- [Pandas](https://pandas.pydata.org/) - 数据处理

---

**祝您选品顺利，大卖！** 🚀📈