"""
Camera Monitoring Module
Detects car entry and monitors parking slots
"""

import cv2
import numpy as np
from typing import Optional, Callable
import logging
import time
from datetime import datetime

logger = logging.getLogger(__name__)


class CameraMonitor:
    """Monitors camera feed for car entry detection"""
    
    def __init__(self, camera_id: int = 0, background_frames: int = 30):
        self.camera_id = camera_id
        self.cap: Optional[cv2.VideoCapture] = None
        self.background_subtractor = cv2.createBackgroundSubtractorMOG2(
            history=500,
            varThreshold=16,
            detectShadows=True
        )
        self.background_frames = background_frames
        self.frame_count = 0
        self.car_detected_callback: Optional[Callable] = None
        self.is_initialized = False
    
    def initialize(self) -> bool:
        """Initialize camera and background model"""
        try:
            self.cap = cv2.VideoCapture(self.camera_id)
            if not self.cap.isOpened():
                logger.error(f"Could not open camera {self.camera_id}")
                return False
            
            # Initialize background model
            logger.info("Initializing background model...")
            for _ in range(self.background_frames):
                ret, frame = self.cap.read()
                if ret:
                    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                    self.background_subtractor.apply(gray)
                else:
                    logger.error("Failed to read frames for background initialization")
                    return False
            
            self.is_initialized = True
            logger.info("Camera initialized successfully")
            return True
        except Exception as e:
            logger.error(f"Error initializing camera: {e}")
            return False
    
    def set_car_detected_callback(self, callback: Callable):
        """Set callback function for when a car is detected"""
        self.car_detected_callback = callback
    
    def detect_car_entry(self, frame: np.ndarray) -> bool:
        """Detect if a car has entered the parking area"""
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        fg_mask = self.background_subtractor.apply(gray)
        
        # Remove shadows
        fg_mask[fg_mask == 127] = 0
        
        # Apply morphological operations to clean up
        kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (5, 5))
        fg_mask = cv2.morphologyEx(fg_mask, cv2.MORPH_OPEN, kernel, iterations=2)
        fg_mask = cv2.morphologyEx(fg_mask, cv2.MORPH_CLOSE, kernel, iterations=2)
        
        # Find contours
        contours, _ = cv2.findContours(fg_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        # Check for large moving objects (cars)
        min_area = frame.shape[0] * frame.shape[1] * 0.01  # 1% of frame area
        max_area = frame.shape[0] * frame.shape[1] * 0.5  # 50% of frame area
        
        for contour in contours:
            area = cv2.contourArea(contour)
            if min_area < area < max_area:
                # Get bounding box
                x, y, w, h = cv2.boundingRect(contour)
                aspect_ratio = w / h if h > 0 else 0
                
                # Filter by aspect ratio (cars are typically wider than tall)
                if 1.2 < aspect_ratio < 3.5:
                    return True
        
        return False
    
    def monitor(self, show_preview: bool = False):
        """Monitor camera feed continuously"""
        if not self.is_initialized:
            if not self.initialize():
                return
        
        logger.info("Starting camera monitoring. Press 'q' to quit")
        
        last_detection_time = 0
        detection_cooldown = 5  # seconds between detections
        
        while True:
            ret, frame = self.cap.read()
            if not ret:
                logger.error("Failed to read frame")
                break
            
            self.frame_count += 1
            
            # Detect car entry (only check every 10 frames for performance)
            if self.frame_count % 10 == 0:
                car_detected = self.detect_car_entry(frame)
                current_time = time.time()
                
                if car_detected and (current_time - last_detection_time) > detection_cooldown:
                    last_detection_time = current_time
                    logger.info("Car entry detected!")
                    
                    # Call callback if set
                    if self.car_detected_callback:
                        try:
                            self.car_detected_callback(frame)
                        except Exception as e:
                            logger.error(f"Error in car detection callback: {e}")
            
            # Show preview
            if show_preview:
                # Draw detection zone
                h, w = frame.shape[:2]
                cv2.rectangle(frame, (0, 0), (w, h), (0, 255, 0), 2)
                cv2.putText(frame, "Monitoring...", (10, 30),
                           cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
                
                cv2.imshow('Camera Monitor', frame)
                
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break
        
        self.release()
    
    def release(self):
        """Release camera resources"""
        if self.cap:
            self.cap.release()
        cv2.destroyAllWindows()
        logger.info("Camera released")


if __name__ == "__main__":
    # Test camera monitor
    logging.basicConfig(level=logging.INFO)
    
    def on_car_detected(frame):
        print(f"Car detected at {datetime.now()}")
        cv2.imwrite(f"car_detected_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg", frame)
    
    monitor = CameraMonitor(camera_id=0)
    monitor.set_car_detected_callback(on_car_detected)
    monitor.monitor(show_preview=True)







