import os
import sys
import time
import html
import io

# 1. 解决 Windows 环境乱码
if sys.platform.startswith('win'):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)

def get_file_icon(name, is_dir):
    if is_dir: return "📁"
    ext = os.path.splitext(name)[1].lower()
    icons = {'.py': '🐍', '.js': '📦', '.json': '⚙️', '.md': '📝', '.txt': '📄', '.css': '🎨', '.html': '🌐'}
    return icons.get(ext, "📄")

def list_directory_tg(target_path):
    try:
        items = sorted(os.listdir(target_path),
                       key=lambda x: (not os.path.isdir(os.path.join(target_path, x)), x.lower()))
        exclude = {'.git', 'node_modules', '__pycache__', 'tupian', 'dist'}

        lines = []
        for item in items:
            if item in exclude: continue
            path = os.path.join(target_path, item)
            is_dir = os.path.isdir(path)
            stats = os.stat(path)

            # 格式化时间
            mtime = time.strftime('%m-%d %H:%M', time.localtime(stats.st_mtime))
            # 格式化大小 (使用 >6.1f 实现右对齐)
            size = f"{stats.st_size/1024:>6.1f}K" if not is_dir else "  [DIR]"
            icon = get_file_icon(item, is_dir)
            name = item + ('/' if is_dir else '')

            # 核心排版：时间 | 大小 | 图标 名称
            line = f"{mtime} | {size} | {icon} {name}"
            # 这里的转义是为了防止文件名里的特殊字符破坏 HTML 结构
            lines.append(html.escape(line))

        return "\n".join(lines) if lines else "此目录空空如也..."
    except Exception as e:
        return f"❌ 错误: {e}"

def main():
    if len(sys.argv) < 3: return
    # sys.argv[1] 是路径或指令，sys.argv[2] 是结果输出目录
    path_arg = sys.argv[1].strip()
    img_dir = sys.argv[2]

    # 如果参数是指令关键词，则默认查当前目录
    target_path = path_arg if os.path.isdir(path_arg) else "."
    report_path = os.path.join(img_dir, "last_report.txt")

    # 构建带样式的 HTML 报告
    header = f"<b>📂 PROJECT EXPLORER</b>\n"
    header += f"<code>PATH: {html.escape(os.path.abspath(target_path))}</code>\n"
    header += "━━━━━━━━━━━━━━━━━━\n"

    body = list_directory_tg(target_path)

    # 包装在 <pre> 中确保字符等宽对齐
    full_content = header + f"<pre>{body}</pre>" + f"\n━━━━━━━━━━━━━━━━━━\n按时同步: {time.strftime('%H:%M:%S')}"

    try:
        # 确保输出目录存在
        if not os.path.exists(img_dir):
            os.makedirs(img_dir)
        with open(report_path, "w", encoding="utf-8") as f:
            f.write(full_content)
        print(f"✅ 适配版仪表盘已生成至: {report_path}")
    except Exception as e:
        print(f"❌ 写入错误: {e}")

if __name__ == "__main__":
    main()