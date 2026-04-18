import cv2

cap = cv2.VideoCapture("C:/Users/deonb/Videos/cars.mp4")

print("Opened:", cap.isOpened())

ret, frame = cap.read()
print("First frame read:", ret)

if ret:
    cv2.imwrite("video_test_frame.jpg", frame)

cap.release()
