export default function TrafficStream() {
  return (
    <div style={{ textAlign: "center" }}>
      <h2>🚦 Live Traffic Feed</h2>
      <img
        src="/video_feed"   // Flask will serve this via proxy
        alt="Traffic stream"
        style={{
          maxWidth: "100%",
          borderRadius: "12px",
          border: "2px solid #ccc",
          marginTop: "10px"
        }}
      />
    </div>
  );
}
