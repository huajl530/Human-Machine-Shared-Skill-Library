from playwright.sync_api import sync_playwright
import sys
import shutil
from pathlib import Path
import time
import os  # <--- 必须补上这个，否则 BASE_PATH 会报错

# 1. 彻底解决控制台乱码
sys.stdout.reconfigure(encoding='utf-8')

# ================= 动态配置区 =================
# 获取当前脚本所在的文件夹路径
BASE_PATH = os.path.dirname(os.path.abspath(__file__))

# 设定输出目录为 tupian 文件夹
SAVE_DIR = os.path.join(BASE_PATH, "tupian")

# 自动创建文件夹
if not os.path.exists(SAVE_DIR):
    os.makedirs(SAVE_DIR)
# ==========================================

def find_browser():
    paths = [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        shutil.which("chrome"),
        shutil.which("msedge")
    ]
    for p in paths:
        if p and Path(p).exists():
            return str(p)
    return None

def agent_search_fixed():
    browser_path = find_browser()
    if not browser_path:
        print("❌ 没找到浏览器，请手动确认 Chrome 路径。")
        return

    with sync_playwright() as p:
        browser = p.chromium.launch(
            executable_path=browser_path, 
            headless=False,
            args=["--no-sandbox", "--disable-blink-features=AutomationControlled"]
        )
        context = browser.new_context(viewport={'width': 1280, 'height': 800})
        page = context.new_page()

        try:
            print(f"🚀 正在启动: {browser_path}")
            page.goto("https://www.baidu.com", wait_until="networkidle")

            try:
                page.wait_for_selector("input[name='wd']", timeout=5000)
                page.fill("input[name='wd']", "hao123 网")
            except:
                print("⚠️ 尝试使用键盘聚焦...")
                page.keyboard.press("/")
                time.sleep(0.5)
                page.keyboard.type("hao123 网", delay=50)
            
            page.keyboard.press("Enter")

            print("⏳ 等待搜索结果...")
            page.wait_for_load_state("networkidle")
            time.sleep(2)

            first_link = page.locator("h3 a, .t a").first
            
            with context.expect_page() as new_page_info:
                first_link.click()
            new_page = new_page_info.value
            
            new_page.wait_for_load_state("domcontentloaded")
            print(f"✅ 已成功进入: {new_page.title()}")
            
            # --- 💡 这里是修改的核心：将结果存入 tupian 文件夹 ---
            content = new_page.evaluate("() => document.body.innerText")
            
            # 组合成完整的动态路径
            report_file = os.path.join(SAVE_DIR, "mx_final_report.txt")
            
            # 写入文件
            Path(report_file).write_text(content[:2000], encoding="utf-8")
            print(f"💾 结果已存入: {report_file}")
            
        except Exception as e:
            print(f"❌ 运行失败: {str(e)}")
        finally:
            time.sleep(5)
            browser.close()

if __name__ == "__main__":
    agent_search_fixed()