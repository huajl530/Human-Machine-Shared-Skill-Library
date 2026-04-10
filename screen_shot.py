import os
import datetime
import pyautogui
import time
import sys
import ctypes  # 新增：用于调用 Windows API

# 1. 强制使用 UTF-8 编码
sys.stdout.reconfigure(encoding='utf-8')

# ================= 动态配置区 =================
# 获取当前脚本所在的文件夹路径 (即 mini 文件夹)
BASE_PATH = os.path.dirname(os.path.abspath(__file__))

# 自动定位到脚本同级目录下的 tupian 文件夹
# 这样无论项目在 C 盘还是 D 盘，都会自动指向 .../mini/tupian
SAVE_DIR = os.path.join(BASE_PATH, "tupian")
# ==========================================

def capture_for_telegram():
    if not os.path.exists(SAVE_DIR):
        os.makedirs(SAVE_DIR)

    # --- 💡 核心优化：隐藏当前黑窗口 ---
    # 获取当前控制台窗口句柄
    whnd = ctypes.windll.kernel32.GetConsoleWindow()
    if whnd != 0:
        # 6 代表 SW_MINIMIZE（最小化），也可以用 0 代表 SW_HIDE（完全隐藏）
        ctypes.windll.user32.ShowWindow(whnd, 6)
        # 给窗口消失留出足够的动画时间，否则截出来的图可能会有残影
        time.sleep(0.8) 

    # 文件名处理
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    img_name = f"shot_{timestamp}.png"
    img_path = os.path.join(SAVE_DIR, img_name)

    try:
        print(f"📸 正在截取全屏幕...")
        
        # 截图并保存
        screenshot = pyautogui.screenshot()
        screenshot.save(img_path)
        
        # --- 截图完成后，如果需要，可以把窗口恢复 ---
        # ctypes.windll.user32.ShowWindow(whnd, 9) # 9 代表恢复并激活窗口

        print(f"✅ 截图成功！文件名: {img_name}")
        print(f"📍 图片已永久保存在基地。")
        
    except Exception as e:
        print(f"❌ 截图过程中发生错误: {e}")

if __name__ == "__main__":
    capture_for_telegram()