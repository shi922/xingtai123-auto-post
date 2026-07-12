#!/usr/bin/env python3
"""
邢台123 招聘自动发布脚本

自动登录 www.xingtai123.com 并在招聘板块发布信息。

使用前：
  1. pip install playwright
  2. playwright install chromium
  3. 设置环境变量（或复制 .env.example 为 .env 填好）

用法：
  python xingtai123_post.py                     # 随机选一条内容
  python xingtai123_post.py --variant 2          # 用第3条备选
  python xingtai123_post.py --content "自定义..." # 自定义内容
"""

import os
import sys
import time
import random
import argparse
from pathlib import Path

# ── 备选内容（每次轮换避免重复封号） ──────────────────────
CONTENT_VARIANTS = [
    "招聘饭店后厨杂工，40岁以上，踏实肯干，电话17363099093，祝村镇石西村",
    "招饭店后厨杂工1名，40岁以上的，干活麻利，联系电话17363099093，祝村镇石西村",
    "招聘后厨杂工，40岁以上优先，工作稳定，电话联系17363099093，祝村镇石西村",
    "饭店招后厨杂工，40岁以上，身体健康，详询17363099093，邢台祝村镇石西村",
    "招后厨杂工，40岁以上，有经验优先，工资面议，电话17363099093，祝村镇",
]


def get_credentials():
    """从环境变量或 .env 文件读取账号密码"""
    # 优先环境变量
    phone = os.environ.get("XT_PHONE")
    password = os.environ.get("XT_PASSWORD")
    if phone and password:
        return phone, password

    # 尝试读 .env 文件
    env_path = Path(__file__).parent / ".env"
    if env_path.exists():
        for line in env_path.read_text().strip().splitlines():
            if "=" not in line or line.startswith("#"):
                continue
            k, v = line.split("=", 1)
            k, v = k.strip(), v.strip().strip("\"'")
            if k == "XT_PHONE":
                phone = v
            elif k == "XT_PASSWORD":
                password = v
        if phone and password:
            return phone, password

    print("❌ 未找到账号密码！")
    print("   请设置环境变量 XT_PHONE 和 XT_PASSWORD")
    print("   或创建 .env 文件：")
    print("     XT_PHONE=你的手机号")
    print("     XT_PASSWORD=你的密码")
    sys.exit(1)


def wait_for_captcha(page, description="验证码"):
    """
    截图并等待用户输入验证码。
    返回用户输入的验证码字符串。
    """
    screenshot_path = f"captcha_{int(time.time())}.png"
    page.screenshot(path=screenshot_path)
    print(f"  📸 已截图保存为 {screenshot_path}")
    return input(f"  👀 请输入{description}（查看截图 {screenshot_path}）: ").strip()


def run(content: str):
    """主流程"""
    phone, password = get_credentials()

    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print("❌ 缺少 playwright 库")
        print("   请运行: pip install playwright && playwright install chromium")
        sys.exit(1)

    with sync_playwright() as p:
        # 启动 Chromium
        browser = p.chromium.launch(headless=False)
        context = browser.new_context(
            viewport={"width": 1280, "height": 900},
            locale="zh-CN",
        )
        page = context.new_page()

        # ── 第1步：登录 ──────────────────────────────────
        print("\n[1/5] 打开登录页...")
        page.goto("https://www.xingtai123.com/zhaopin/dl.asp")
        page.wait_for_load_state("networkidle")
        time.sleep(1)

        print("[2/5] 填写登录信息...")
        # 填写手机号
        phone_input = page.locator("input[type='text']").first
        phone_input.fill(phone)
        time.sleep(0.5)

        # 填写密码
        password_input = page.locator("input[type='password']")
        password_input.fill(password)
        time.sleep(0.5)

        # 读取并填写验证码
        captcha_login = wait_for_captcha(page, "登录验证码（4位数字）")
        # 验证码输入框（密码后面的 text 框）
        captcha_input = page.locator("input[type='text']").nth(1)
        captcha_input.fill(captcha_login)
        time.sleep(0.5)

        # 点击登录
        page.get_by_role("button", name="登录").click()
        time.sleep(3)
        page.wait_for_load_state("networkidle")

        # 检查是否登录成功（页面是否跳转）
        current_url = page.url
        if "dl.asp" in current_url:
            print("  ❌ 登录失败！可能是验证码错误")
            page.screenshot(path="login_failed.png")
            print("  截图已保存: login_failed.png")
            browser.close()
            sys.exit(1)

        print("  ✅ 登录成功！")
        page.screenshot(path="login_success.png")
        time.sleep(1)

        # ── 第2步：发布信息 ──────────────────────────────
        print(f"\n[3/5] 打开发布页...")
        page.goto("https://www.xingtai123.com/zhaopin/index-ft.asp")
        page.wait_for_load_state("networkidle")
        time.sleep(1)

        print("[4/5] 填写招聘信息...")
        # 选择信息类型 - 选"招聘"
        select_box = page.locator("select")
        select_box.select_option("招聘")
        time.sleep(0.5)

        # 填写内容（60字限制）
        content_input = page.locator("input[type='text']").first
        content_input.fill(content)
        time.sleep(0.5)

        # 读取并填写验证码
        captcha_post = wait_for_captcha(page, "发布验证码（5位数字）")
        # 验证码输入框（可能是另一个 input）
        inputs = page.locator("input[type='text']")
        count = inputs.count()
        if count >= 3:
            inputs.nth(2).fill(captcha_post)
        else:
            inputs.last.fill(captcha_post)
        time.sleep(0.5)

        # 点击发布
        print("[5/5] 点击发布...")
        page.get_by_role("button", name="发布").click()
        time.sleep(3)
        page.wait_for_load_state("networkidle")

        # ── 第3步：验证 ──────────────────────────────────
        print("  搜索验证中...")
        page.goto("https://www.xingtai123.com/zhaopin/")
        page.wait_for_load_state("networkidle")
        time.sleep(1)

        search_input = page.locator("input[type='text']").first
        search_input.fill("后厨")
        page.get_by_role("button", name="搜索").click()
        time.sleep(2)

        page_content = page.content()
        if "后厨" in page_content and phone in page_content:
            print("  ✅ 发布成功！招聘信息已在列表中！")
        else:
            print("  ⚠️  没在搜索结果中看到，可能是排队审核中")
        page.screenshot(path="verify_result.png")

        # ── 结束 ─────────────────────────────────────────
        print(f"\n📋 发布内容: {content}")
        print("✅ 全部完成！")
        browser.close()


def main():
    parser = argparse.ArgumentParser(description="邢台123招聘自动发布")
    parser.add_argument("--variant", type=int, default=-1,
                       help=f"内容变体编号 (0-{len(CONTENT_VARIANTS)-1})")
    parser.add_argument("--content", type=str, default="",
                       help="自定义发布内容")
    args = parser.parse_args()

    if args.content:
        content = args.content
    elif args.variant >= 0:
        content = CONTENT_VARIANTS[args.variant % len(CONTENT_VARIANTS)]
    else:
        content = random.choice(CONTENT_VARIANTS)

    print(f"📋 发布内容: {content}")
    run(content)


if __name__ == "__main__":
    main()
