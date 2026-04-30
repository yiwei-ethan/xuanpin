"""
飞书集成演示 - 将选品决策分析结果发送到飞书群

使用方式：
  1. 在飞书群中添加自定义机器人，获取 Webhook URL
  2. 将 Webhook URL 填入 .env 文件：FEISHU_WEBHOOK_URL=your_url
  3. 运行本脚本：python demo_feishu.py

  或者直接设置环境变量：
    set FEISHU_WEBHOOK_URL=https://open.feishu.cn/open-apis/bot/v2/hook/xxx
    python demo_feishu.py
"""

import os
import sys
from dotenv import load_dotenv

# 加载 .env 文件
load_dotenv()

from decision_agent import CrossBorderDecisionAgent
from feishu_bot import send_decision_report, send_simple_notification


def get_webhook_url() -> str:
    """获取飞书 Webhook URL（从环境变量）"""
    url = os.getenv("FEISHU_WEBHOOK_URL", "").strip()
    if not url:
        print("=" * 60)
        print("⚠️  未配置飞书 Webhook URL")
        print()
        print("请按以下步骤配置：")
        print("1. 在飞书群中添加「自定义机器人」")
        print("2. 复制 Webhook URL")
        print("3. 粘贴到 .env 文件中：")
        print("   FEISHU_WEBHOOK_URL=https://open.feishu.cn/open-apis/bot/v2/hook/xxx")
        print()
        print("或者直接设置环境变量：")
        print("   set FEISHU_WEBHOOK_URL=https://open.feishu.cn/open-apis/bot/v2/hook/xxx")
        print("=" * 60)
    return url


def get_sign_key():
    """获取飞书签名校验密钥（从环境变量）"""
    return os.getenv("FEISHU_SIGN_KEY", "").strip() or None


def demo_run_and_send():
    """
    演示：运行选品决策分析，并将结果发送到飞书
    """
    webhook_url = get_webhook_url()
    sign_key = get_sign_key()

    # 用户输入产品关键词
    keyword = input("请输入产品关键词（直接回车默认 yoga mat）: ").strip() or "yoga mat"

    print(f"\n{'='*60}")
    print(f"🚀 开始选品决策分析：{keyword}")
    print(f"{'='*60}\n")

    # 1. 运行决策分析
    agent = CrossBorderDecisionAgent()
    result = agent.run(keyword=keyword)

    # 2. 发送到飞书
    if webhook_url:
        print(f"\n{'='*60}")
        print("📤 正在发送结果到飞书...")
        print(f"{'='*60}\n")

        success = send_decision_report(webhook_url, result, sign_key)

        if success:
            print("✅ 决策报告已成功发送到飞书！")
        else:
            print("❌ 发送到飞书失败，请检查 Webhook URL 是否正确")
            # 尝试发送简化版
            print("\n尝试发送简化通知...")
            simple_ok = send_simple_notification(
                webhook_url, keyword, result["final_score"], result["final_decision"], sign_key
            )
            if simple_ok:
                print("✅ 简化通知发送成功")
            else:
                print("❌ 简化通知也发送失败")
    else:
        print("\n💡 提示：配置 Webhook URL 后可自动发送报告到飞书群")

    return result


def demo_send_custom_report():
    """
    演示：手动构建状态并发送预置测试报告到飞书
    """
    webhook_url = get_webhook_url()
    sign_key = get_sign_key()
    if not webhook_url:
        return

    print("发送预置测试报告到飞书...")

    from tests.conftest import create_final_decision_high_state

    state = create_final_decision_high_state()
    state["keyword"] = "yoga mat (高分测试)"

    success = send_decision_report(webhook_url, state, sign_key)
    if success:
        print("✅ 高分测试报告已发送")
    else:
        print("❌ 发送失败")

    from tests.conftest import create_final_decision_medium_state

    state2 = create_final_decision_medium_state()
    state2["keyword"] = "yoga mat (中分测试)"

    success2 = send_decision_report(webhook_url, state2, sign_key)
    if success2:
        print("✅ 中分测试报告已发送")
    else:
        print("❌ 发送失败")


if __name__ == "__main__":
    print("=" * 60)
    print("📤 飞书集成演示 - 跨境电商选品决策系统")
    print("=" * 60)
    print()
    print("请选择演示模式：")
    print("  1. 完整流程：运行分析 + 发送到飞书")
    print("  2. 仅发送：发送预置测试报告到飞书")
    print()

    choice = input("请输入选项 (1 或 2，默认 1): ").strip() or "1"

    if choice == "2":
        demo_send_custom_report()
    else:
        demo_run_and_send()
