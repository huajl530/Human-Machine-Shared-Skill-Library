import sys, os, io, html

# 1. 强制 UTF-8 (解决图1中看到的控制台乱码可能导致的问题)
if sys.platform.startswith('win'):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)

# 2. 路径对齐
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
IMG_DIR = os.path.join(BASE_DIR, "tupian")

def process_file():
    # 获取文件名参数，如果没有则默认 2323.txt
    target_filename = sys.argv[1] if len(sys.argv) > 1 else "2323.txt"
    
    # 🌟 关键：从 tupian 目录下寻找目标文件
    target_path = os.path.join(IMG_DIR, target_filename)
    
    if not os.path.exists(target_path):
        # 如果文件不在 tupian 里，试试根目录
        target_path = os.path.join(BASE_DIR, target_filename)

    if not os.path.exists(target_path):
        return f"❌ 找不到文件: {target_filename}"

    try:
        with open(target_path, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()

        # 🌟 构建 HTML 卡片 (模仿菜单脚本的成功经验)
        header = f"📄 <b>文件预览: {html.escape(target_filename)}</b>\n━━━━━━━━━━━━━━━━━━\n"
        
        # 将文本包装在 <pre> 中保持换行，或者直接处理换行
        safe_content = html.escape(content[:1500]) # 截取前1500字防止超限
        
        footer = "\n━━━━━━━━━━━━━━━━━━\n✅ 内容读取完毕"
        
        full_html = header + f"<pre>{safe_content}</pre>" + footer

        # 🌟 写入主程序监控的“命门”文件
        output_file = os.path.join(IMG_DIR, "last_report.txt")
        with open(output_file, "w", encoding="utf-8") as f_out:
            f_out.write(full_html)
            
        return "✅ 报告已生成"
    except Exception as e:
        return f"❌ 处理失败: {str(e)}"

if __name__ == "__main__":
    print(process_file())