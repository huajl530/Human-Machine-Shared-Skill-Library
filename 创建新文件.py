import os
import sys

def main():
    # 接收从 mini_claw.py 传过来的参数
    if len(sys.argv) > 1 and sys.argv[1].strip():
        file_name = sys.argv[1].strip()
    else:
        file_name = "新文件.txt" # 默认名

    # 💡 自动补全后缀名：如果用户没写后缀，默认加 .txt
    if "." not in file_name:
        file_name += ".txt"

    try:
        if not os.path.exists(file_name):
            with open(file_name, 'w', encoding='utf-8') as f:
                f.write("") # 创建一个空的 UTF-8 文件
            print(f"📄 成功创建文件: {file_name}")
        else:
            print(f"⚠️ 文件 [{file_name}] 已存在，未做修改。")
    except Exception as e:
        print(f"❌ 创建文件失败: {e}")

if __name__ == "__main__":
    main()