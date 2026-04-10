import sys
import time
import requests
import base64
import io
import os
import datetime
import getpass  # 新增：用于获取系统用户名
from playwright.sync_api import sync_playwright
from PIL import Image
import win32clipboard

# 1. 环境准备：解决控制台输出乱码
sys.stdout.reconfigure(encoding='utf-8')

# ================= 动态配置区 =================
# 自动获取当前 Windows 用户的 Local AppData 路径，定位 Chrome 配置
LOCAL_APP_DATA = os.environ.get('LOCALAPPDATA')
CHROME_DATA_DIR = os.path.join(LOCAL_APP_DATA, r"Google\Chrome\User Data\Default")

# 自动获取当前脚本所在的文件夹路径 (即 mini 文件夹)
BASE_PATH = os.path.dirname(os.path.abspath(__file__))
SAVE_DIR = os.path.join(BASE_PATH, "tupian")

# 如果图片目录不存在，自动创建
if not os.path.exists(SAVE_DIR):
    os.makedirs(SAVE_DIR)

PROMPT = "画白狼"
SAVE_NAME = f"gemini_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
# 最终的动态图片完整路径
IMG_PATH = os.path.join(SAVE_DIR, SAVE_NAME)
# ==========================================

def send_to_clipboard(file_path):
    """将保存的本地图片推送到 Windows 剪贴板"""
    try:
        image = Image.open(file_path)
        output = io.BytesIO()
        image.convert("RGB").save(output, "BMP")
        data = output.getvalue()[14:]  # 移除 BMP 文件头
        output.close()

        win32clipboard.OpenClipboard()
        win32clipboard.EmptyClipboard()
        win32clipboard.SetClipboardData(win32clipboard.CF_DIB, data)
        win32clipboard.CloseClipboard()
        print(f"📋 【同步成功】图片已进入剪贴板。")
    except Exception as e:
        print(f"❌ 剪贴板同步失败: {e}")

def gemini_automation():
    with sync_playwright() as p:
        print(f"🔧 正在启动 Chrome 环境...")
        print(f"📂 使用数据目录: {CHROME_DATA_DIR}")
        
        try:
            context = p.chromium.launch_persistent_context(
                user_data_dir=CHROME_DATA_DIR,
                headless=False,
                channel="chrome",
                args=["--no-sandbox", "--disable-blink-features=AutomationControlled"]
            )
        except Exception as e:
            print(f"❌ 启动失败！提示：请关闭所有已打开的 Chrome 窗口再运行。")
            print(f"错误详情: {e}")
            return

        page = context.new_page()
        
        try:
            # 1. 访问 Gemini
            print(f"🌐 正在访问 Gemini 并发送指令: {PROMPT}")
            page.goto("https://gemini.google.com/app")
            
            input_selector = "div[contenteditable='true'], textarea[aria-label*='输入']"
            page.wait_for_selector(input_selector)
            
            page.fill(input_selector, PROMPT)
            page.keyboard.press("Enter")

            # 2. 动态检测图片生成
            print("⏳ AI 正在绘图，监测中...")
            img_selector = "img[src*='googleusercontent.com'], img[alt*='生成']"
            
            target_img = None
            for i in range(25): 
                time.sleep(3)
                imgs = page.locator(img_selector).all()
                if len(imgs) > 0:
                    for img in reversed(imgs):
                        box = img.bounding_box()
                        if box and box['width'] > 200:
                            target_img = img
                            break
                    if target_img: break
                print(f"   [检测进度 {i+1}/25] 等待渲染...")

            if not target_img:
                print("❌ 抓取失败：超时。")
                return

            # 3. 精准元素截图
            print("📸 发现图片，正在捕获...")
            target_img.scroll_into_view_if_needed()
            time.sleep(2) 
            
            # 使用上面定义的动态 IMG_PATH
            target_img.screenshot(path=IMG_PATH)
            print(f"✅ 【保存成功】路径: {IMG_PATH}")

            # 4. 执行剪贴板同步
            send_to_clipboard(IMG_PATH)

            # 5. 图片转 Base64 
            with open(IMG_PATH, "rb") as f:
                img_base64 = base64.b64encode(f.read()).decode('utf-8')

            print("🚀 正在推送至 OpenClaw 系统...")
            # 后面接你的推送逻辑...

        except Exception as e:
            print(f"🔥 运行中出错: {e}")
        finally:
            print("⌛ 窗口将在 2 秒后关闭...")
            time.sleep(2)
            context.close()

if __name__ == "__main__":
    gemini_automation()