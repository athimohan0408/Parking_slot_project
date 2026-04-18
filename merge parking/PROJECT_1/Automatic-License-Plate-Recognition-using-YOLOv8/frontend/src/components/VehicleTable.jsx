import React from "react";

function VehicleTable({ vehicles }) {
  if (!vehicles || vehicles.length === 0) {
    return <p>No vehicles found</p>;
  }

  return (
    <table
      width="100%"
      style={{
        borderCollapse: "collapse",
        marginTop: "15px",
        color: "white"
      }}
    >
      <thead>
        <tr>
          {["ID", "Car ID", "Plate", "Confidence", "First Seen", "Last Seen", "Source"].map(h => (
            <th
              key={h}
              style={{ border: "1px solid #555", padding: "8px" }}
            >
              {h}
            </th>
          ))}
        </tr>
      </thead>

      <tbody>
        {vehicles.map(v => (
          <tr key={v.id} style={{ background: "#1f1f1f" }}>
            <td style={{ border: "1px solid #555", padding: "6px" }}>{v.id}</td>
            <td style={{ border: "1px solid #555", padding: "6px" }}>{v.car_id}</td>
            <td style={{ border: "1px solid #555", padding: "6px" }}>{v.license_number}</td>
            <td style={{ border: "1px solid #555", padding: "6px" }}>{v.confidence}</td>
            <td style={{ border: "1px solid #555", padding: "6px" }}>{v.first_seen}</td>
            <td style={{ border: "1px solid #555", padding: "6px" }}>{v.last_seen}</td>
            <td style={{ border: "1px solid #555", padding: "6px" }}>{v.source}</td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}

export default VehicleTable;