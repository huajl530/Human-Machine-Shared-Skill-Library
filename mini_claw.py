import warnings
# 1. 屏蔽过时警告
warnings.filterwarnings("ignore", category=DeprecationWarning)

import os
import sys
import subprocess
import time
import json
import asyncio
from telegram import Update
from telegram.ext import Application, MessageHandler, filters, ContextTypes
import ollama
from openai import OpenAI

# --- 1. 环境编码与输出修正 ---
if sys.platform.startswith('win'):
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)

# --- 2. 核心路径配置 ---
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CONFIG_PATH = os.path.join(BASE_DIR, "config.json")
MODEL_ID = "qwen2.5:0.5b" 

# --- 3. 核心辅助函数 ---
def load_config():
    if not os.path.exists(CONFIG_PATH):
        return {"commands": [], "tg_token": "", "qwen_key": "", "force_local": False}
    try:
        with open(CONFIG_PATH, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        print(f"❌ 配置文件读取异常: {e}", flush=True)
        return {"commands": [], "tg_token": "", "qwen_key": "", "force_local": False}

# --- 4. 逻辑引擎 ---
def execute_master_logic(user_text):
    start_time = time.time()
    files_to_send = []
    config = load_config()
    commands = config.get("commands", [])
    
    force_local_cfg = config.get("force_local", False)
    user_wants_local = user_text.strip().startswith("本地")
    clean_input = user_text.replace("本地", "", 1).strip() if user_wants_local else user_text.strip()
    
    print(f"\n📩 [收到消息]: {user_text}", flush=True)

    # A. 脚本匹配逻辑
    for item in commands:
        kw = str(item['keyword']).strip().lower()
        script = str(item['script']).strip()
        
        if kw and clean_input.lower().startswith(kw):
            try:
                args = clean_input[len(kw):].strip()
                script_path = os.path.join(BASE_DIR, script)
                if not os.path.exists(script_path):
                    return f"❌ 找不到脚本: {script}", []
                
                print(f"⚙️  执行任务: {script} | 传入参数: {args}", flush=True)
                subprocess.run(f'python "{script}" "{args}"', shell=True, cwd=BASE_DIR)
                
                # 等待脚本完成写入
                time.sleep(2.0) 
                
                extra_report_text = ""
                search_paths = [BASE_DIR, os.path.join(BASE_DIR, "tupian")]
                
                for p in search_paths:
                    if os.path.exists(p):
                        for file in os.listdir(p):
                            f_path = os.path.join(p, file)
                            # 识别图片和文本
                            if os.path.isfile(f_path) and file.lower().endswith((".png", ".jpg", ".jpeg", ".txt")):
                                if os.path.getmtime(f_path) >= start_time:
                                    files_to_send.append(f_path)
                                    
                                    # 💡 新增：如果是 TXT 报告，读取内容用于消息预览
                                    if file.lower().endswith(".txt"):
                                        try:
                                            with open(f_path, 'r', encoding='utf-8') as rf:
                                                # 读取前 800 字，避免消息超长
                                                content_preview = rf.read(800)
                                                extra_report_text = f"\n\n📄 【报告摘要】:\n{content_preview}..."
                                        except Exception as read_err:
                                            print(f"⚠️ 读取报告预览失败: {read_err}")
                
                return f"✅ 指令 [{kw}] 处理完成{extra_report_text}", files_to_send
            except Exception as e:
                print(f"❌ 运行失败: {e}", flush=True)
                return f"❌ 脚本运行出错: {e}", []

    # B. AI 聊天逻辑
    qwen_api_key = config.get("qwen_key", "").strip()
    if not force_local_cfg and not user_wants_local and qwen_api_key.startswith("sk-"):
        print("☁️  正在请求云端 AI...", end="", flush=True)
        try:
            client = OpenAI(api_key=qwen_api_key, base_url="https://api.kilo.ai/api/gateway")
            completion = client.chat.completions.create(
                model="kilo-auto/free",
                messages=[{'role': 'user', 'content': clean_input}]
            )
            print(" [完成]", flush=True)
            return completion.choices[0].message.content, []
        except Exception as e:
            print(f" [失败: {e}]", flush=True)

    # C. 本地模型兜底
    print(f"🏠 启用本地模型 ({MODEL_ID})...", end="", flush=True)
    try:
        res = ollama.chat(model=MODEL_ID, messages=[{'role': 'user', 'content': clean_input}])
        print(" [完成]", flush=True)
        tag = "【本地】" if (force_local_cfg or user_wants_local) else "【本地兜底】"
        return f"{tag}\n{res['message']['content']}", []
    except Exception as e:
        print(f" [失败: {e}]", flush=True)
        return f"🤖 AI 助手掉线了: {e}", []

# --- 5. Telegram 事件处理 ---
async def tg_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.message.text: return
    loop = asyncio.get_running_loop()
    response_text, response_files = await loop.run_in_executor(None, execute_master_logic, update.message.text)
    
    # 发送文字（含预览内容）
    if response_text: 
        await update.message.reply_text(response_text)
    
    # 发送附件
    if response_files:
        for f in response_files:
            try:
                with open(f, 'rb') as doc: 
                    if f.lower().endswith((".png", ".jpg", ".jpeg")):
                        await update.message.reply_photo(photo=doc)
                    elif f.lower().endswith(".txt"):
                        await update.message.reply_document(document=doc, filename=os.path.basename(f))
            except Exception as e: 
                print(f"❌ 发送文件失败: {e}", flush=True)

# --- 6. 主启动流程 ---
async def main():
    config = load_config()
    token = config.get("tg_token", "").strip()
    if not token:
        print("\n❌ 错误: 未配置 TG_TOKEN", flush=True)
        return

    application = Application.builder().token(token).build()
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, tg_handler))
    
    print("\n" + "★"*35, flush=True)
    print("      🛡️  ClawMini 指挥部机器人")
    print(f"      📡  状态: 正在监听 Telegram...")
    print("★"*35 + "\n", flush=True)

    async with application:
        await application.initialize()
        await application.start()
        await application.updater.start_polling()
        await asyncio.Event().wait()

if __name__ == '__main__':
    if sys.platform.startswith('win'):
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n👋 机器人已手动安全下线。", flush=True)