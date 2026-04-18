from ultralytics import YOLO
import cv2
import numpy as np
from paddleocr import PaddleOCR

print("✅ Python started")
print("✅ YOLO import OK")
print("✅ OpenCV import OK")
print("✅ PaddleOCR import OK")

model = YOLO("yolov8n.pt")
print("✅ YOLO model loaded")
