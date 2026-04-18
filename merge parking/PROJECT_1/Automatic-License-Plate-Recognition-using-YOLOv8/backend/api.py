from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from typing import List

from .database import (
    fetch_all_vehicles,
    fetch_vehicle_by_id,
    search_by_plate,
)
from .schemas import Vehicle
from . import parking_api


app = FastAPI(
    title="Parking & ANPR Backend API",
    description="Unified API for parking slot detection and automatic number plate recognition",
    version="1.0",
)


# CORS CONFIG
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:5174",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Include parking-related routes
app.include_router(parking_api.router)


@app.get("/")
def root():
    return {"message": "Parking & ANPR Backend API is running"}


@app.get("/vehicles", response_model=List[Vehicle])
def get_all_vehicles():
    return fetch_all_vehicles()


@app.get("/vehicles/{vehicle_id}", response_model=Vehicle)
def get_vehicle(vehicle_id: int):
    vehicle = fetch_vehicle_by_id(vehicle_id)
    if not vehicle:
        raise HTTPException(status_code=404, detail="Vehicle not found")
    return vehicle


@app.get("/search", response_model=List[Vehicle])
def search_vehicle(plate: str):
    return search_by_plate(plate)
