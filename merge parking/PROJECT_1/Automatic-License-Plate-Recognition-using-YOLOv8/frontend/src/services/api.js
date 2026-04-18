import axios from "axios";

const API_BASE = "http://127.0.0.1:8000";

export const getAllVehicles = () =>
  axios.get(`${API_BASE}/vehicles`);

export const searchByPlate = (plate) =>
  axios.get(`${API_BASE}/search`, { params: { plate } });

// Parking-related APIs
export const getParkingSlots = () =>
  axios.get(`${API_BASE}/parking/slots`);
