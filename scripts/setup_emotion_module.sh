#!/bin/bash
mkdir -p emotion-recognition/mediapipe
curl -L -o emotion-recognition/mediapipe/face_landmarker.task \
  https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/latest/face_landmarker.task

echo "✅ 模型文件下载完成"