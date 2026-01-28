import cv2
import time
import os
from emotion_service import EmotionService  # 👈 这里会引用你刚才的文件

def main():
    video_path = "1.mp4"
    
    # 1. 检查文件
    if not os.path.exists(video_path):
        print(f"❌ 找不到文件: {video_path}")
        # 如果你只是想测试，不想上传视频，取消下面这行的注释用摄像头
        # video_path = 0 
        return

    # 2. 初始化
    print("🚀 正在初始化服务...")
    # frame_skip=3 表示每3帧处理一次，skip越多越快
    service = EmotionService(frame_skip=3) 

    cap = cv2.VideoCapture(video_path)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    print(f"📂 开始处理视频，总帧数: {total_frames}")
    print("-" * 50)
    print(f"{'帧号':<6} | {'表情':<10} | {'置信度':<6} | {'参与度':<6}")
    print("-" * 50)

    try:
        frame_idx = 0
        while True:
            ret, frame = cap.read()
            if not ret: break
            
            frame_idx += 1
            
            # --- 调用你的模块 ---
            result = service.analyze_frame(frame)
            
            # 只有处理了的帧(没被跳过的)才会有返回值
            if result:
                emo = result['emotion']
                conf = result['confidence']
                eng = result['engagement']
                print(f"{frame_idx:<6} | {emo:<10} | {conf:<6.2f} | {eng:<6.2f}")

    except KeyboardInterrupt:
        print("停止")
        
    cap.release()
    print("✅ 完成")

if __name__ == "__main__":
    main()