# detailed_diagnose.py
import os
import sys

VOICE_MODULE_PATH = "/Users/shaohui/Desktop/HiEcho/voice_module/learningfriend_clean"
sys.path.insert(0, VOICE_MODULE_PATH)


def diagnose_structure():
    """详细诊断目录结构"""
    print("详细诊断目录结构...")

    # 检查关键文件
    key_files = [
        "src/__init__.py",
        "src/pipeline/__init__.py",
        "src/pipeline/voice_pipeline.py",
        "src/asr/__init__.py",
        "src/asr/asr_service.py",
        "src/tts/__init__.py",
        "src/tts/tts_service.py",
        "src/llm/__init__.py",
        "src/llm/llm_service.py",
        "config/__init__.py",
        "config/config.py",
        "requirements.txt",
        "main.py",
    ]

    for file in key_files:
        full_path = os.path.join(VOICE_MODULE_PATH, file)
        if os.path.exists(full_path):
            print(f"✓ {file}")
        else:
            print(f"✗ {file} - 文件缺失")


def check_python_files():
    """检查Python文件内容"""
    print("\n检查关键Python文件...")

    files_to_check = [
        "src/pipeline/voice_pipeline.py",
        "src/asr/asr_service.py",
        "src/tts/tts_service.py",
        "src/llm/llm_service.py",
    ]

    for file in files_to_check:
        full_path = os.path.join(VOICE_MODULE_PATH, file)
        if os.path.exists(full_path):
            with open(full_path, "r", encoding="utf-8") as f:
                content = f.read()
                # 检查类名
                if "class" in content:
                    lines = content.split("\n")
                    class_lines = [
                        line for line in lines if line.strip().startswith("class ")
                    ]
                    if class_lines:
                        print(f"✓ {file}: {class_lines[0].strip()}")
                    else:
                        print(f"⚠ {file}: 没有找到类定义")
        else:
            print(f"✗ {file}: 文件不存在")


if __name__ == "__main__":
    diagnose_structure()
    check_python_files()
