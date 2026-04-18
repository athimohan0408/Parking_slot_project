from db import insert_vehicle

insert_vehicle(
    car_id=1,
    vehicle_type="car",
    license_number="KL07AB1234",
    confidence=0.92,
    first_seen=10,
    last_seen=250,
    source="sample_video"
)

print("✅ Dummy vehicle inserted")
