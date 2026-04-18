"""
QR Code Scanner Module
Scans QR codes for car identification
"""

import cv2
import numpy as np
from typing import Optional, Tuple
import logging
import time

try:
    from pyzbar import pyzbar
    QR_AVAILABLE = True
except ImportError:
    QR_AVAILABLE = False
    logging.warning("pyzbar not available. QR scanning will be limited. Install with: pip install pyzbar")

logger = logging.getLogger(__name__)


class QRScanner:
    """Scans QR codes from camera or images"""
    
    def __init__(self, camera_id: int = 0):
        self.camera_id = camera_id
        self.cap: Optional[cv2.VideoCapture] = None
        self.last_scan_time = 0
        self.scan_cooldown = 1.0  # seconds between scans
    
    def initialize(self) -> bool:
        """Initialize camera"""
        try:
            self.cap = cv2.VideoCapture(self.camera_id)
            if not self.cap.isOpened():
                logger.error(f"Could not open camera {self.camera_id}")
                return False
            return True
        except Exception as e:
            logger.error(f"Error initializing camera: {e}")
            return False
    
    def scan_frame(self, frame: np.ndarray) -> Optional[str]:
        """Scan QR code from a frame"""
        if not QR_AVAILABLE:
            logger.warning("QR scanning not available (pyzbar not installed)")
            return None
        
        try:
            # Decode QR codes
            decoded_objects = pyzbar.decode(frame)
            
            for obj in decoded_objects:
                qr_data = obj.data.decode('utf-8')
                logger.info(f"QR code detected: {qr_data}")
                return qr_data
            
            return None
        except Exception as e:
            logger.error(f"Error scanning QR code: {e}")
            return None
    
    def scan_camera(self, timeout: float = 30.0, show_preview: bool = True) -> Optional[str]:
        """Scan QR code from camera feed"""
        if not self.cap:
            if not self.initialize():
                return None
        
        start_time = time.time()
        logger.info("Scanning for QR code...")
        
        while True:
            ret, frame = self.cap.read()
            if not ret:
                logger.error("Failed to read frame")
                break
            
            # Check timeout
            if time.time() - start_time > timeout:
                logger.warning("QR scan timeout")
                break
            
            # Scan for QR code (throttle scanning)
            current_time = time.time()
            if current_time - self.last_scan_time > self.scan_cooldown:
                qr_data = self.scan_frame(frame)
                self.last_scan_time = current_time
                
                if qr_data:
                    if show_preview:
                        cv2.destroyAllWindows()
                    return qr_data
            
            # Show preview
            if show_preview:
                # Draw scan indicator
                h, w = frame.shape[:2]
                cv2.rectangle(frame, (w//4, h//4), (3*w//4, 3*h//4), (0, 255, 0), 2)
                cv2.putText(frame, "Scan QR Code", (w//4, h//4 - 10),
                           cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
                cv2.putText(frame, f"Time: {int(timeout - (time.time() - start_time))}s", 
                           (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
                
                cv2.imshow('QR Scanner', frame)
                
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break
        
        if show_preview:
            cv2.destroyAllWindows()
        return None
    
    def scan_image(self, image_path: str) -> Optional[str]:
        """Scan QR code from image file"""
        frame = cv2.imread(image_path)
        if frame is None:
            logger.error(f"Could not read image: {image_path}")
            return None
        return self.scan_frame(frame)
    
    def release(self):
        """Release camera resources"""
        if self.cap:
            self.cap.release()
        cv2.destroyAllWindows()


# Alternative simple QR scanner using OpenCV's built-in QRCodeDetector
class SimpleQRScanner:
    """Simple QR scanner using OpenCV's QRCodeDetector"""
    
    def __init__(self):
        self.detector = cv2.QRCodeDetector()
    
    def scan_frame(self, frame: np.ndarray) -> Optional[str]:
        """Scan QR code from frame"""
        try:
            retval, decoded_info, points, _ = self.detector.detectAndDecodeMulti(frame)
            
            if retval and decoded_info:
                # Return first detected QR code
                for info in decoded_info:
                    if info:
                        logger.info(f"QR code detected: {info}")
                        return info
            return None
        except Exception as e:
            logger.error(f"Error scanning QR code: {e}")
            return None
    
    def scan_image(self, image_path: str) -> Optional[str]:
        """Scan QR code from image file"""
        frame = cv2.imread(image_path)
        if frame is None:
            logger.error(f"Could not read image: {image_path}")
            return None
        return self.scan_frame(frame)


if __name__ == "__main__":
    # Test QR scanner
    logging.basicConfig(level=logging.INFO)
    
    scanner = QRScanner(camera_id=0) if QR_AVAILABLE else SimpleQRScanner()
    
    print("QR Code Scanner Test")
    print("=" * 50)
    print("Scanning for QR code...")
    
    if hasattr(scanner, 'scan_camera'):
        qr_data = scanner.scan_camera(timeout=30.0, show_preview=True)
    else:
        # Test with image file if available
        import os
        test_image = "test_qr.jpg"
        if os.path.exists(test_image):
            qr_data = scanner.scan_image(test_image)
        else:
            print("No camera available and no test image found")
            qr_data = None
    
    if qr_data:
        print(f"\nQR Code Scanned: {qr_data}")
    else:
        print("\nNo QR code detected")







