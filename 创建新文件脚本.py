import os
import sys

def main():
    # 💡 sys.argv[0] 是脚本名，sys.argv[1] 才是传进来的参数
    if len(sys.argv) > 1 and sys.argv[1].strip():
        name = sys.argv[1].strip()
    else:
        name = "默认文件夹" # 如果直接双击运行，没传参数，就用这个

    try:
        if not os.path.exists(name):
            os.makedirs(name)
            print(f"✅ 成功创建: {name}")
        else:
            print(f"⚠️ {name} 已存在，跳过")
    except Exception as e:
        print(f"❌ 失败: {e}")

if __name__ == "__main__":
    main()