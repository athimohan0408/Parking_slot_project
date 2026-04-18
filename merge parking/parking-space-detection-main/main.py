import cv2
import pickle
import cvzone
import numpy as np

from db_operations import (
    initialize_parking_slots,
    update_slot_status,
    insert_detection_history
)

# Parking slot size
width, height = 115, 50

# Video source
cap = cv2.VideoCapture('carPark.mp4')

# Load parking slot positions
with open('CarParkPos', 'rb') as f:
    posList = pickle.load(f)

# 🔥 AUTO-INITIALIZE SLOTS IN DATABASE (RUNS ONCE)
initialize_parking_slots(posList, width, height)

def checkParkingSpace(imgPro):
    spaceCounter = 0

    for slot_id, pos in enumerate(posList, start=1):
        x, y = pos

        imgCrop = imgPro[y:y + height, x:x + width]
        count = cv2.countNonZero(imgCrop)

        cvzone.putTextRect(
            img, str(count),
            (x, y + height - 2),
            scale=1, thickness=2, offset=0,
            colorT=(255, 255, 255), colorR=(0, 0, 255)
        )

        if count < 900:
            color = (0, 255, 0)
            thickness = 2
            spaceCounter += 1

            update_slot_status(slot_id, 0)
            insert_detection_history(slot_id, "Free")

        else:
            color = (0, 0, 255)
            thickness = 2

            update_slot_status(slot_id, 1)
            insert_detection_history(slot_id, "Occupied")

        cv2.rectangle(
            img,
            pos,
            (pos[0] + width, pos[1] + height),
            color,
            thickness
        )

    cvzone.putTextRect(
        img,
        f'Available spots : {spaceCounter}/{len(posList)}',
        (50, 50),
        scale=2, thickness=1, offset=2,
        colorR=(0, 0, 0)
    )

# ================= MAIN LOOP =================

while True:

    if cap.get(cv2.CAP_PROP_POS_FRAMES) == cap.get(cv2.CAP_PROP_FRAME_COUNT):
        cap.set(cv2.CAP_PROP_POS_FRAMES, 0)

    success, img = cap.read()
    if not success:
        break

    imgGray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    imgBlur = cv2.GaussianBlur(imgGray, (3, 3), 1)

    imgThreshold = cv2.adaptiveThreshold(
        imgBlur, 255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY_INV,
        25, 16
    )

    imgMedian = cv2.medianBlur(imgThreshold, 5)
    kernel = np.ones((3, 3), np.uint8)
    imgDilate = cv2.dilate(imgMedian, kernel, iterations=1)

    checkParkingSpace(imgDilate)

    cv2.imshow("Parking Space Detection", img)

    if cv2.waitKey(15) & 0xFF == 27:
        break

cap.release()
cv2.destroyAllWindows()
