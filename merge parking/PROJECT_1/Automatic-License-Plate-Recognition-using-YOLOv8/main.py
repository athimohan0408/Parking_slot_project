from ultralytics import YOLO
import cv2
import numpy as np
import re
import os

from sort.sort import Sort
from util import preprocess_plate, read_license_plate
from db import insert_vehicle


# =========================
# HELPERS
# =========================
def clean_plate(text):
    return re.sub(r"[^A-Z0-9]", "", text.upper())


def center(box):
    x1, y1, x2, y2 = box
    return ((x1 + x2) / 2, (y1 + y2) / 2)


def distance(p1, p2):
    return ((p1[0] - p2[0]) ** 2 + (p1[1] - p2[1]) ** 2) ** 0.5


# =========================
# INITIALIZE
# =========================
mot_tracker = Sort()

coco_model = YOLO("yolov8n.pt")
plate_model = YOLO("license_plate_detector.pt")

VIDEO_SOURCE = "C:/Users/deonb/Videos/cars.mp4"
cap = cv2.VideoCapture(VIDEO_SOURCE)

if not cap.isOpened():
    print("❌ Video not opened")
    exit()

vehicles = [2, 3, 5, 7]  # car, bike, bus, truck
frame_nmr = -1

vehicle_registry = {}

os.makedirs("debug_plates", exist_ok=True)

print("▶ Processing video...")


# =========================
# PROCESS VIDEO
# =========================
while True:
    ret, frame = cap.read()
    if not ret:
        break

    frame_nmr += 1

    # -------------------------
    # VEHICLE DETECTION
    # -------------------------
    detections = coco_model(
        frame,
        conf=0.25,
        iou=0.5,
        imgsz=640
    )[0]

    detections_ = []
    for det in detections.boxes.data.tolist():
        x1, y1, x2, y2, score, class_id = det
        if int(class_id) in vehicles:
            detections_.append([x1, y1, x2, y2, score])

    # -------------------------
    # TRACKING
    # -------------------------
    if len(detections_) > 0:
        detections_ = np.array(detections_)
        tracks = mot_tracker.update(detections_)
    else:
        tracks = np.empty((0, 5))

    # -------------------------
    # LICENSE PLATE DETECTION
    # -------------------------
    plates = plate_model(frame)[0]

    for lp in plates.boxes.data.tolist():
        px1, py1, px2, py2, _, _ = lp
        plate_box = [px1, py1, px2, py2]
        plate_center = center(plate_box)

        # 🔥 DISTANCE-BASED MATCHING (CRITICAL FIX)
        best_car_id = None
        best_dist = float("inf")

        for trk in tracks:
            tx1, ty1, tx2, ty2, car_id = trk
            car_box = [tx1, ty1, tx2, ty2]
            car_center = center(car_box)

            # Plate must be ABOVE or NEAR the car center
            if plate_center[1] > car_center[1]:
                continue

            d = distance(plate_center, car_center)

            if d < best_dist:
                best_dist = d
                best_car_id = int(car_id)

        if best_car_id is None:
            continue

        car_id = best_car_id

        # -------------------------
        # VEHICLE REGISTRY
        # -------------------------
        if car_id not in vehicle_registry:
            vehicle_registry[car_id] = {
                "best_plate": "",
                "best_conf": 0.0,
                "first_seen": frame_nmr,
                "last_seen": frame_nmr
            }

        vehicle_registry[car_id]["last_seen"] = frame_nmr

        # Skip OCR if already confident
        if vehicle_registry[car_id]["best_conf"] >= 0.80:
            continue

        crop = frame[int(py1):int(py2), int(px1):int(px2)]
        if crop.size == 0:
            continue

        processed = preprocess_plate(crop)

        # Save for debugging
        cv2.imwrite(
            f"debug_plates/car{car_id}_f{frame_nmr}.jpg",
            processed
        )

        text, conf = read_license_plate(processed)

        if text:
            text = clean_plate(text)
            if conf > vehicle_registry[car_id]["best_conf"]:
                vehicle_registry[car_id]["best_plate"] = text
                vehicle_registry[car_id]["best_conf"] = conf


cap.release()

print(f"✔ Vehicles detected: {len(vehicle_registry)}")
print("▶ Inserting into database...")


# =========================
# INSERT INTO DATABASE
# =========================
for car_id, data in vehicle_registry.items():
    insert_vehicle(
        car_id=car_id,
        vehicle_type="car",
        license_number=data["best_plate"],
        confidence=data["best_conf"],
        first_seen=data["first_seen"],
        last_seen=data["last_seen"],
        source="cars.mp4"
    )

print("✅ DONE")
