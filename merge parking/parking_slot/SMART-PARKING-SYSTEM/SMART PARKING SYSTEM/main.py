"""
Main Entry Point for Smart Parking System
Coordinates camera monitoring, QR scanning, and parking assignment
"""

import logging
import time
from datetime import datetime
from parking_manager import ParkingManager
from camera_monitor import CameraMonitor
from qr_scanner import QRScanner, SimpleQRScanner
import threading

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class SmartParkingSystem:
    """Main system coordinating all components"""
    
    def __init__(self):
        self.parking_manager = ParkingManager()
        self.camera_monitor = CameraMonitor(camera_id=0)
        try:
            self.qr_scanner = QRScanner(camera_id=1)  # Use different camera for QR
        except:
            self.qr_scanner = SimpleQRScanner()
        
        self.monitoring_active = False
        self.qr_scan_active = False
    
    def on_car_detected(self, frame):
        """Callback when car is detected at entry"""
        logger.info("=" * 50)
        logger.info("CAR ENTRY DETECTED!")
        logger.info("=" * 50)
        
        # Start QR scanning process
        self.scan_and_assign()
    
    def scan_and_assign(self):
        """Scan QR code and assign parking slot"""
        logger.info("Starting QR code scan...")
        
        try:
            # Scan QR code
            if hasattr(self.qr_scanner, 'scan_camera'):
                qr_code = self.qr_scanner.scan_camera(timeout=30.0, show_preview=True)
            else:
                # Manual QR input for testing
                qr_code = input("Enter QR code (or press Enter to skip): ").strip()
                if not qr_code:
                    logger.warning("No QR code provided")
                    return
                qr_code = qr_code or f"QR_{datetime.now().strftime('%Y%m%d%H%M%S')}"
            
            if qr_code:
                logger.info(f"QR Code scanned: {qr_code}")
                
                # Assign parking slot
                slot = self.parking_manager.assign_slot(qr_code)
                
                if slot:
                    logger.info("=" * 50)
                    logger.info("PARKING ASSIGNED!")
                    logger.info(f"Slot ID: {slot.slot_id}")
                    logger.info(f"Lane: {slot.lane_number}, Slot Number: {slot.slot_number}")
                    logger.info(f"Position: ({slot.position_x}, {slot.position_y})")
                    logger.info(f"Instructions: Go to Lane {slot.lane_number}, Slot {slot.slot_number}")
                    logger.info("=" * 50)
                    
                    # Display on screen (you can enhance this with GUI)
                    print("\n" + "=" * 50)
                    print(f"🎯 DIRECTIONS FOR DRIVER:")
                    print(f"   Please proceed to: {slot.slot_id}")
                    print(f"   Lane {slot.lane_number}, Slot {slot.slot_number}")
                    print("=" * 50 + "\n")
                else:
                    logger.warning("No parking slots available")
                    print("\n⚠️  SORRY: No parking slots available at this time.\n")
            else:
                logger.warning("No QR code detected")
        
        except Exception as e:
            logger.error(f"Error in scan and assign: {e}", exc_info=True)
    
    def start_monitoring(self, show_preview: bool = True):
        """Start monitoring for car entries"""
        logger.info("Starting Smart Parking System...")
        
        # Set up callback
        self.camera_monitor.set_car_detected_callback(self.on_car_detected)
        
        # Display system status
        stats = self.parking_manager.get_statistics()
        logger.info(f"Parking Status: {stats['vacant']}/{stats['total_slots']} slots available")
        
        # Start monitoring
        logger.info("Monitoring camera for car entries...")
        logger.info("Press Ctrl+C to stop")
        
        try:
            self.camera_monitor.monitor(show_preview=show_preview)
        except KeyboardInterrupt:
            logger.info("Stopping monitoring...")
        finally:
            self.camera_monitor.release()
            if hasattr(self.qr_scanner, 'release'):
                self.qr_scanner.release()
    
    def manual_entry(self):
        """Manual car entry (for testing without camera)"""
        logger.info("Manual Entry Mode")
        print("\n" + "=" * 50)
        print("MANUAL CAR ENTRY")
        print("=" * 50)
        
        qr_code = input("Enter QR Code: ").strip()
        if not qr_code:
            logger.warning("No QR code provided")
            return
        
        vehicle_type = input("Vehicle Type (car/bike/truck) [car]: ").strip() or "car"
        
        slot = self.parking_manager.assign_slot(qr_code, vehicle_type=vehicle_type)
        
        if slot:
            print(f"\n✅ Slot assigned: {slot.slot_id}")
            print(f"   Lane {slot.lane_number}, Slot {slot.slot_number}")
            print(f"   Directions: Go to Lane {slot.lane_number}, Slot {slot.slot_number}\n")
        else:
            print("\n❌ No parking slots available\n")


def main():
    """Main function"""
    import sys
    
    system = SmartParkingSystem()
    
    if len(sys.argv) > 1 and sys.argv[1] == '--manual':
        # Manual entry mode
        while True:
            try:
                system.manual_entry()
                cont = input("Process another car? (y/n): ").strip().lower()
                if cont != 'y':
                    break
            except KeyboardInterrupt:
                break
    else:
        # Automatic monitoring mode
        system.start_monitoring(show_preview=True)


if __name__ == "__main__":
    main()






