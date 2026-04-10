import os
import sys

def main():
    # 接收参数：关键词后的所有内容
    if len(sys.argv) < 2:
        print("❌ 没收到任何内容")
        return

    raw_args = sys.argv[1].strip()
    
    # 💡 核心修改：按第一个空格分割
    # split(None, 1) 会自动处理多个空格，并只分割出第一个词
    parts = raw_args.split(None, 1)
    
    if len(parts) < 2:
        print("❌ 格式不对。请输入：文件名 代码内容 (中间用空格隔开)")
        return

    file_name = parts[0].strip()
    code_content = parts[1].strip()

    try:
        # 直接写入（覆盖模式）
        with open(file_name, 'w', encoding='utf-8') as f:
            f.write(code_content)
            
        print(f"🚀 注入成功！")
        print(f"📂 文件: {file_name}")
        print(f"📝 内容: {code_content[:20]}...") # 只显示前20个字，防止刷屏
        
    except Exception as e:
        print(f"❌ 修改失败: {e}")

if __name__ == "__main__":
    main()