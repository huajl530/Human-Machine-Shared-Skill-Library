import os
import sys

def main():
    # 接收参数格式： 文件名:内容
    if len(sys.argv) < 2 or ":" not in sys.argv[1]:
        print("❌ 格式错误！请使用：文件名:代码内容")
        return

    try:
        raw_args = sys.argv[1].strip()
        # 即使代码里有冒号，我们也只以第一个冒号分割
        file_name, code_content = raw_args.split(":", 1)
        
        file_name = file_name.strip()
        code_content = code_content.strip()

        # 💡 核心逻辑：直接写入，不强加任何后缀
        # 'w' 模式会直接用新代码覆盖旧代码
        with open(file_name, 'w', encoding='utf-8') as f:
            f.write(code_content)
            
        print(f"🚀 代码已注入！目标文件: [{file_name}]")
        print(f"📝 写入长度: {len(code_content)} 字符")
        
    except Exception as e:
        print(f"❌ 注入失败: {e}")

if __name__ == "__main__":
    main()