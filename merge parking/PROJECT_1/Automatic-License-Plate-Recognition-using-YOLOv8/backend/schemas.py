from pydantic import BaseModel
from typing import Optional


class Vehicle(BaseModel):
    id: int
    car_id: int
    vehicle_type: Optional[str]
    license_number: Optional[str]
    confidence: Optional[float]
    first_seen: Optional[int]
    last_seen: Optional[int]
    source: Optional[str]
