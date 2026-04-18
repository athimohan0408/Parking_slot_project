"""
Smart Parking Management System
Main module for parking slot management and nearest slot assignment
"""

import json
import os
from datetime import datetime
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, asdict
from enum import Enum
import logging

logger = logging.getLogger(__name__)


class SlotStatus(Enum):
    """Parking slot status"""
    VACANT = "vacant"
    OCCUPIED = "occupied"
    RESERVED = "reserved"
    MAINTENANCE = "maintenance"


@dataclass
class ParkingSlot:
    """Represents a parking slot"""
    slot_id: str
    lane_number: int
    slot_number: int
    position_x: float  # X coordinate (0-100, percentage)
    position_y: float  # Y coordinate (0-100, percentage)
    status: SlotStatus = SlotStatus.VACANT
    car_id: Optional[str] = None
    entry_time: Optional[str] = None
    qr_code: Optional[str] = None
    vehicle_type: Optional[str] = None  # car, bike, truck, etc.

    def to_dict(self):
        """Convert to dictionary"""
        data = asdict(self)
        data['status'] = self.status.value
        return data


class ParkingManager:
    """Manages parking slots and assignments"""
    
    def __init__(self, config_file: str = "parking_config.json"):
        self.config_file = config_file
        self.slots: Dict[str, ParkingSlot] = {}
        self.entry_point = (0, 50)  # Entry point coordinates (x, y) as percentage
        self.total_slots = 0
        self.load_config()
    
    def load_config(self):
        """Load parking configuration"""
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r') as f:
                    config = json.load(f)
                    self.total_slots = config.get('total_slots', 36)
                    self.entry_point = tuple(config.get('entry_point', [0, 50]))
                    self._initialize_slots(config.get('slots', []))
                    logger.info(f"Loaded {len(self.slots)} slots from config")
            except Exception as e:
                logger.error(f"Error loading config: {e}")
                self._create_default_config()
        else:
            self._create_default_config()
    
    def _create_default_config(self):
        """Create default parking configuration (6 lanes, 6 slots per lane)"""
        self.total_slots = 36
        slots = []
        slot_id = 1
        
        # Create 6 lanes with 6 slots each
        for lane in range(1, 7):
            for slot in range(1, 7):
                # Calculate position (lanes arranged in 3 rows, 2 columns)
                row = (lane - 1) // 2
                col = (lane - 1) % 2
                
                # Position within lane (slots arranged vertically)
                slot_pos_in_lane = (slot - 1) / 6
                
                position_x = 15 + col * 40 + (col * 10)  # Left: 15%, Right: 65%
                position_y = 10 + row * 26 + slot_pos_in_lane * 22  # Distribute vertically
                
                slots.append({
                    'slot_id': f"L{lane}_S{slot}",
                    'lane_number': lane,
                    'slot_number': slot,
                    'position_x': position_x,
                    'position_y': position_y,
                    'status': 'vacant'
                })
                slot_id += 1
        
        config = {
            'total_slots': self.total_slots,
            'entry_point': list(self.entry_point),
            'slots': slots
        }
        
        with open(self.config_file, 'w') as f:
            json.dump(config, f, indent=2)
        
        self._initialize_slots(slots)
        logger.info(f"Created default config with {len(self.slots)} slots")
    
    def _initialize_slots(self, slots_data: List[Dict]):
        """Initialize parking slots from configuration"""
        self.slots = {}
        for slot_data in slots_data:
            slot = ParkingSlot(
                slot_id=slot_data['slot_id'],
                lane_number=slot_data['lane_number'],
                slot_number=slot_data['slot_number'],
                position_x=slot_data['position_x'],
                position_y=slot_data['position_y'],
                status=SlotStatus(slot_data.get('status', 'vacant')),
                car_id=slot_data.get('car_id'),
                entry_time=slot_data.get('entry_time'),
                qr_code=slot_data.get('qr_code'),
                vehicle_type=slot_data.get('vehicle_type')
            )
            self.slots[slot.slot_id] = slot
    
    def save_config(self):
        """Save current configuration to file"""
        config = {
            'total_slots': self.total_slots,
            'entry_point': list(self.entry_point),
            'slots': [slot.to_dict() for slot in self.slots.values()]
        }
        
        with open(self.config_file, 'w') as f:
            json.dump(config, f, indent=2)
    
    def get_vacant_slots(self) -> List[ParkingSlot]:
        """Get all vacant slots"""
        return [slot for slot in self.slots.values() if slot.status == SlotStatus.VACANT]
    
    def get_occupied_slots(self) -> List[ParkingSlot]:
        """Get all occupied slots"""
        return [slot for slot in self.slots.values() if slot.status == SlotStatus.OCCUPIED]
    
    def find_nearest_slot(self, entry_point: Optional[Tuple[float, float]] = None) -> Optional[ParkingSlot]:
        """Find the nearest available parking slot from entry point"""
        vacant_slots = self.get_vacant_slots()
        
        if not vacant_slots:
            return None
        
        entry = entry_point or self.entry_point
        
        # Calculate distance from entry point to each slot
        def calculate_distance(slot: ParkingSlot) -> float:
            dx = slot.position_x - entry[0]
            dy = slot.position_y - entry[1]
            return (dx ** 2 + dy ** 2) ** 0.5
        
        # Sort by distance and return nearest
        nearest_slot = min(vacant_slots, key=calculate_distance)
        return nearest_slot
    
    def assign_slot(self, qr_code: str, car_id: Optional[str] = None, 
                   vehicle_type: Optional[str] = None) -> Optional[ParkingSlot]:
        """Assign nearest available slot to a car"""
        slot = self.find_nearest_slot()
        
        if slot is None:
            logger.warning("No vacant slots available")
            return None
        
        slot.status = SlotStatus.OCCUPIED
        slot.car_id = car_id or f"CAR_{datetime.now().strftime('%Y%m%d%H%M%S')}"
        slot.qr_code = qr_code
        slot.entry_time = datetime.now().isoformat()
        slot.vehicle_type = vehicle_type or "car"
        
        self.save_config()
        logger.info(f"Assigned slot {slot.slot_id} to car {slot.car_id} (QR: {qr_code})")
        return slot
    
    def release_slot(self, slot_id: str) -> bool:
        """Release a parking slot"""
        if slot_id not in self.slots:
            logger.error(f"Slot {slot_id} not found")
            return False
        
        slot = self.slots[slot_id]
        slot.status = SlotStatus.VACANT
        slot.car_id = None
        slot.entry_time = None
        slot.qr_code = None
        slot.vehicle_type = None
        
        self.save_config()
        logger.info(f"Released slot {slot_id}")
        return True
    
    def get_slot_by_qr(self, qr_code: str) -> Optional[ParkingSlot]:
        """Find slot by QR code"""
        for slot in self.slots.values():
            if slot.qr_code == qr_code:
                return slot
        return None
    
    def get_statistics(self) -> Dict:
        """Get parking statistics"""
        vacant_count = len(self.get_vacant_slots())
        occupied_count = len(self.get_occupied_slots())
        
        return {
            'total_slots': self.total_slots,
            'vacant': vacant_count,
            'occupied': occupied_count,
            'occupancy_rate': (occupied_count / self.total_slots * 100) if self.total_slots > 0 else 0,
            'available': vacant_count > 0
        }
    
    def get_all_slots(self) -> List[Dict]:
        """Get all slots as dictionaries"""
        return [slot.to_dict() for slot in self.slots.values()]


if __name__ == "__main__":
    # Test the parking manager
    manager = ParkingManager()
    
    print("Parking Manager Test")
    print("=" * 50)
    stats = manager.get_statistics()
    print(f"Total Slots: {stats['total_slots']}")
    print(f"Vacant: {stats['vacant']}")
    print(f"Occupied: {stats['occupied']}")
    
    # Test assignment
    slot = manager.assign_slot("QR123456", "CAR001", "car")
    if slot:
        print(f"\nAssigned Slot: {slot.slot_id}")
        print(f"Position: ({slot.position_x}, {slot.position_y})")
        print(f"Lane: {slot.lane_number}, Slot: {slot.slot_number}")







