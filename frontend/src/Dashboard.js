import React, { useEffect, useState } from "react";
import axios from "axios";
import "./Dashboard.css";

function Dashboard() {
  const [vehicleCount, setVehicleCount] = useState(0);
  const [waitTime, setWaitTime] = useState(0);
  const [plates, setPlates] = useState([]);

  useEffect(() => {
    const interval = setInterval(async () => {
      try {
        const res = await axios.get("http://localhost:5000/detect");  // ✅ Backend API
        setVehicleCount(res.data.vehicle_count);
        setWaitTime(res.data.wait_time);
        setPlates(res.data.plates);
      } catch (err) {
        console.error("Error fetching data", err);
      }
    }, 2000);

    return () => clearInterval(interval);
  }, []);

  return (
    <div className="dashboard">
      <h1 className="title">Traffic Dashboard</h1>

      {/* ✅ Video feed */}
      <div className="card video-card">
        <h2>Live Traffic Feed</h2>
        <img
          src="http://localhost:5000/video"
          alt="Traffic Feed"
          className="traffic-video"
        />
      </div>

      {/* ✅ Vehicle stats */}
      <div className="card">
        <h2>Traffic Stats</h2>
        <p><b>Vehicle Count:</b> {vehicleCount}</p>
        <p><b>Estimated Wait Time:</b> {waitTime} sec</p>
      </div>

      {/* ✅ Plates */}
      <div className="card">
        <h2>Detected Plates</h2>
        <ul className="plate-list">
          {plates.map((plate, idx) => (
            <li key={idx}>{plate}</li>
          ))}
        </ul>
      </div>
    </div>
  );
}

export default Dashboard;
