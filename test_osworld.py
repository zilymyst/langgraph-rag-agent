import osworld

def main():
    print("OSWorld 包已安装")
    print("可用模块:", dir(osworld))
    # 尝试执行评测
    try:
        result = osworld.run_evaluation()
        print("✅ 评测结果:", result)
    except AttributeError:
        print("⚠️ run_evaluation 不存在，OSWorld 可能需要在特定环境中运行")

if __name__ == "__main__":
    main()