import cv2
import pickle
import numpy as np
import torch
from ultralytics import YOLO
from sort.sort import Sort
from util import preprocess_plate, read_license_plate
from db_config import get_connection
import threading
import time
import logging

logger = logging.getLogger(__name__)

class VisionManager:
    def __init__(self, camera_id, video_source=0, pos_file='CarParkPos', mode='both'):
        """
        mode: 'both' (ALPR + Slots), 'alpr' (ALPR only), 'slots' (Slots only)
        """
        self.camera_id = camera_id
        self.video_source = video_source
        self.pos_file = pos_file
        self.mode = mode
        
        # Original dimensions from your working project
        self.width, self.height = 107, 48 
        self.posList = []
        
        # GPU Setup
        self.device = 'cuda' if torch.cuda.is_available() else 'cpu'
        
        # Load models (Singleton style if multiple instances)
        self.plate_model = YOLO("license_plate_detector.pt")
        if self.device == 'cuda':
            self.plate_model.to(self.device)
        
        self.processed_frame = None
        self.parking_stats = {"total": 0, "occupied": 0, "free": 0, "rate": 0}
        self.detected_plates = [] 
        self.slot_status_cache = []
        
        self.running = False
        self.lock = threading.Lock()
        
        if self.mode in ['both', 'slots']:
            self.load_positions()

    def load_positions(self):
        try:
            with open(self.pos_file, 'rb') as f:
                self.posList = pickle.load(f)
            self.parking_stats["total"] = len(self.posList)
            logger.info(f"CAM-{self.camera_id}: Loaded {len(self.posList)} slots.")
        except:
            logger.warning(f"CAM-{self.camera_id}: No position file found.")

    def process_frame_logic(self, frame):
        display_frame = frame.copy()
        
        # 1. SLOT DETECTION
        if self.mode in ['both', 'slots'] and self.posList:
            img_gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            img_blur = cv2.GaussianBlur(img_gray, (3, 3), 1)
            img_threshold = cv2.adaptiveThreshold(img_blur, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY_INV, 25, 16)
            img_median = cv2.medianBlur(img_threshold, 5)
            img_pro = cv2.dilate(img_median, np.ones((3, 3), np.uint8), iterations=1)

            space_counter = 0
            current_statuses = []
            
            for i, pos in enumerate(self.posList):
                x, y = pos
                img_crop = img_pro[y:y + self.height, x:x + self.width]
                count = cv2.countNonZero(img_crop)
                is_occupied = count > 900
                
                color = (0, 0, 255) if is_occupied else (0, 255, 0)
                overlay = display_frame.copy()
                cv2.rectangle(overlay, (x, y), (x + self.width, y + self.height), color, -1)
                cv2.addWeighted(overlay, 0.3, display_frame, 0.7, 0, display_frame)
                cv2.rectangle(display_frame, (x, y), (x + self.width, y + self.height), color, 2)
                
                if not is_occupied: space_counter += 1
                current_statuses.append(1 if is_occupied else 0)
            
            self.parking_stats = {
                "total": len(self.posList),
                "free": space_counter,
                "occupied": len(self.posList) - space_counter,
                "rate": ( (len(self.posList) - space_counter) / len(self.posList) * 100 ) if len(self.posList)>0 else 0
            }
            self.slot_status_cache = current_statuses

        # 2. ALPR DETECTION
        if self.mode in ['both', 'alpr']:
            plates = self.plate_model(frame, verbose=False, conf=0.5, device=self.device)[0]
            for lp in plates.boxes.data.tolist():
                px1, py1, px2, py2, p_score, _ = lp
                plate_crop = frame[int(py1):int(py2), int(px1):int(px2)]
                
                if plate_crop.size > 0:
                    plate_text, conf = read_license_plate(preprocess_plate(plate_crop))
                    if plate_text:
                        with self.lock:
                            if plate_text not in [d['plate'] for d in self.detected_plates]:
                                entry = {"plate": plate_text, "conf": conf, "time": time.strftime("%H:%M:%S"), "cam": self.camera_id}
                                self.detected_plates.insert(0, entry)
                                self.detected_plates = self.detected_plates[:10]
                                self.update_db_vehicle(plate_text)
                        
                        cv2.rectangle(display_frame, (int(px1), int(py1)), (int(px2), int(py2)), (255, 0, 255), 2)
                        cv2.putText(display_frame, plate_text, (int(px1), int(py1)-10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 0, 255), 2)

        return display_frame

    def update_db_vehicle(self, plate):
        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT id FROM vehicles WHERE plate_number = %s AND status = 'Entered'", (plate,))
            if not cursor.fetchone():
                cursor.execute("INSERT INTO vehicles (plate_number, status) VALUES (%s, 'Entered')", (plate,))
            conn.commit()
            cursor.close()
            conn.close()
        except Exception as e:
            logger.error(f"DB Error: {e}")

    def sync_db(self):
        while self.running:
            if self.slot_status_cache:
                try:
                    conn = get_connection()
                    cursor = conn.cursor()
                    for i, status in enumerate(self.slot_status_cache):
                        cursor.execute("UPDATE parking_slots SET is_occupied = %s WHERE slot_id = %s AND assigned_plate IS NULL", (status, i + 1))
                    conn.commit()
                    cursor.close()
                    conn.close()
                except: pass
            time.sleep(2)

    def run(self):
        cap = cv2.VideoCapture(self.video_source)
        if not cap.isOpened():
            logger.error(f"CAM-{self.camera_id}: Could not open source {self.video_source}")
            return

        self.running = True
        if self.mode in ['both', 'slots']:
            threading.Thread(target=self.sync_db, daemon=True).start()
        
        while self.running:
            success, frame = cap.read()
            if not success:
                if isinstance(self.video_source, str):
                    cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                    continue
                break
            
            frame = cv2.resize(frame, (1100, 720))
            display_frame = self.process_frame_logic(frame)
            
            with self.lock:
                self.processed_frame = display_frame
            
            time.sleep(0.01)
        cap.release()

    def start(self):
        threading.Thread(target=self.run, daemon=True).start()

    def stop(self):
        self.running = False


class MultiCameraManager:
    def __init__(self):
        self.cameras = {}

    def add_camera(self, camera_id, video_source, pos_file=None, mode='both'):
        cam = VisionManager(camera_id, video_source, pos_file, mode)
        self.cameras[camera_id] = cam
        cam.start()
        return cam

    def get_camera(self, camera_id):
        return self.cameras.get(camera_id)

    def get_all_stats(self):
        total_stats = {"total": 0, "occupied": 0, "free": 0}
        all_plates = []
        
        for cam in self.cameras.values():
            total_stats["total"] += cam.parking_stats["total"]
            total_stats["occupied"] += cam.parking_stats["occupied"]
            total_stats["free"] += cam.parking_stats["free"]
            all_plates.extend(cam.detected_plates)
        
        # Sort and unique plates
        all_plates.sort(key=lambda x: x['time'], reverse=True)
        return total_stats, all_plates[:15]
