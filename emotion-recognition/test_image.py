import cv2
import os
from emotion_service import EmotionService

def main():
    image_path = "image.png"

    # 1. 检查图片文件
    if not os.path.exists(image_path):
        print(f"❌ 错误: 找不到文件 '{image_path}'")
        print(f"请确保它在当前目录下: {os.getcwd()}")
        return

    # 2. 初始化服务
    # 关键点: 设置 frame_skip=1，确保它不会跳过这张图
    print("🚀 正在初始化 EmotionService...")
    try:
        service = EmotionService(frame_skip=1)
    except Exception as e:
        print(f"❌ 初始化失败: {e}")
        print("💡 提示: 请确保 'emotion-ferplus-8.onnx' 模型文件已下载到当前目录")
        return

    # 3. 读取图片
    print(f"📸 正在读取 {image_path}...")
    frame = cv2.imread(image_path)
    if frame is None:
        print("❌ 图片解码失败 (可能是格式不支持或文件损坏)")
        return

    # 4. 调用分析
    print("⚡ 正在分析...")
    result = service.analyze_frame(frame)

    # 5. 输出结果
    print("\n" + "="*40)
    if result:
        print(f"✅ 分析成功")
        print(f"   表情 (Emotion):    {result['emotion']}")
        print(f"   置信度 (Conf):     {result['confidence']}")
        print(f"   参与度 (Engage):   {result['engagement']}")
        print(f"   人脸检测 (Face):   {'是' if result['has_face'] else '否'}")
    else:
        print("⚠️ 未返回结果 (可能是没检测到人脸)")
    print("="*40 + "\n")

if __name__ == "__main__":
    main()