import React, { useEffect, useState } from "react";
import {
  getAllVehicles,
  searchByPlate,
  getParkingSlots,
} from "./services/api";
import VehicleTable from "./components/VehicleTable";

function App() {
  const [vehicles, setVehicles] = useState([]);
  const [query, setQuery] = useState("");
  const [slots, setSlots] = useState([]);

  useEffect(() => {
    loadVehicles();
    loadSlots();
  }, []);

  const loadVehicles = async () => {
    const res = await getAllVehicles();
    setVehicles(res.data);
  };

  const search = async () => {
    const res = await searchByPlate(query);
    setVehicles(res.data);
  };

  const loadSlots = async () => {
    const res = await getParkingSlots();
    setSlots(res.data);
  };

  return (
    <div style={{ padding: 20 }}>
      <h1>Parking & ANPR Dashboard</h1>

      {/* ANPR SECTION */}
      <section style={{ marginBottom: 40 }}>
        <h2>License Plate Records</h2>

        <input
          placeholder="Search plate..."
          value={query}
          onChange={(e) => setQuery(e.target.value)}
        />
        <button onClick={search}>Search</button>
        <button onClick={loadVehicles}>Reset</button>

        <VehicleTable vehicles={vehicles} />
      </section>

      {/* PARKING SECTION */}
      <section>
        <h2>Parking Slots</h2>
        <button onClick={loadSlots}>Refresh Slots</button>

        <table border="1" cellPadding="8" style={{ marginTop: 10 }}>
          <thead>
            <tr>
              <th>Slot ID</th>
              <th>Name</th>
              <th>Status</th>
            </tr>
          </thead>
          <tbody>
            {slots.map((slot) => (
              <tr key={slot.slot_id}>
                <td>{slot.slot_id}</td>
                <td>{slot.slot_name}</td>
                <td style={{ color: slot.is_occupied ? "red" : "green" }}>
                  {slot.is_occupied ? "Occupied" : "Free"}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>
    </div>
  );
}

export default App;
