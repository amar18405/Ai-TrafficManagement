import { useEffect, useState } from "react";

export default function TrafficStats() {
  const [stats, setStats] = useState(null);

  useEffect(() => {
    const fetchStats = async () => {
      try {
        const res = await fetch("/stats");   // Flask proxy handles this
        const data = await res.json();
        setStats(data);
      } catch (err) {
        console.error("Error fetching stats:", err);
      }
    };

    fetchStats(); // first call immediately
    const id = setInterval(fetchStats, 1000); // update every second
    return () => clearInterval(id);
  }, []);

  if (!stats) return <p style={{ textAlign: "center" }}>Loading stats…</p>;

  return (
    <div
      style={{
        textAlign: "center",
        marginTop: "20px",
        padding: "12px",
        border: "1px solid #ddd",
        borderRadius: "10px",
        width: "300px",
        margin: "20px auto",
        background: "#fafafa"
      }}
    >
      <h3>📊 Traffic Stats</h3>
      <p>Vehicles: {stats.vehicle_count}</p>
      <p>Wait Time: {stats.wait_time}s</p>
      <p>FPS: {stats.fps?.toFixed?.(1)}</p>
      <p>Source: {stats.source}</p>
    </div>
  );
}
