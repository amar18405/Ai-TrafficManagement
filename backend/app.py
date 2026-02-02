# app.py
import os
import cv2
import time
import threading
from datetime import datetime
from flask import Flask, Response, jsonify, request
from flask_cors import CORS

# Your custom detection + logic
# count_vehicles(frame: np.ndarray) -> int
# adjust_traffic_light(count: int) -> int  (returns wait time in seconds)
from traffic import count_vehicles, adjust_traffic_light

# ------------ Config ------------
DEFAULT_VIDEO_SOURCE = os.environ.get("VIDEO_SOURCE", "TrafficSIH.mp4")
RESTART_ON_END = True      # if True, loops the video when it reaches the end
FRAME_MAX_WIDTH = 960      # resize for smoother streaming; set None to keep original
TARGET_FPS = 24            # soft cap to avoid overloading CPU
# -------------------------------

app = Flask(__name__)
CORS(app, resources={r"/*": {"origins": "*"}})  # allow React dev (http://localhost:3000)

class VideoProcessor:
    def __init__(self, source):
        self.source = source
        self._cap = None
        self._lock = threading.Lock()
        self._stop = threading.Event()

        # shared stats
        self.vehicle_count = 0
        self.wait_time = 0
        self.frame_index = 0
        self.fps = 0.0
        self.last_updated = None

        # cached encoded frame for MJPEG
        self._last_jpeg = None

        self._thread = threading.Thread(target=self._run_loop, daemon=True)
        self._thread.start()

    def set_source(self, source):
        with self._lock:
            self.source = source
            self._reopen()

    def stop(self):
        self._stop.set()
        if self._cap is not None:
            self._cap.release()

    def _reopen(self):
        if self._cap is not None:
            self._cap.release()
        self._cap = cv2.VideoCapture(self.source)

    def _open_if_needed(self):
        if self._cap is None:
            self._cap = cv2.VideoCapture(self.source)
        if not self._cap.isOpened():
            raise RuntimeError(f"Cannot open video source: {self.source}")

    def _encode_frame(self, frame):
        ok, buf = cv2.imencode(".jpg", frame, [int(cv2.IMWRITE_JPEG_QUALITY), 80])
        if ok:
            return buf.tobytes()
        return None

    def _run_loop(self):
        self._open_if_needed()

        prev_time = time.time()
        frame_times = []

        while not self._stop.is_set():
            ret, frame = self._cap.read()
            if not ret:
                if RESTART_ON_END:
                    # loop video
                    self._cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                    continue
                else:
                    # end
                    time.sleep(0.1)
                    continue

            # Optional resize
            if FRAME_MAX_WIDTH is not None and frame.shape[1] > FRAME_MAX_WIDTH:
                h, w = frame.shape[:2]
                new_h = int(h * FRAME_MAX_WIDTH / w)
                frame = cv2.resize(frame, (FRAME_MAX_WIDTH, new_h), interpolation=cv2.INTER_AREA)

            # 1) Count vehicles
            try:
                vc = count_vehicles(frame)
            except Exception as e:
                # fail-safe: don't crash the stream
                vc = 0

            # 2) Compute wait time
            try:
                wt = adjust_traffic_light(vc)
            except Exception as e:
                wt = 0

            # 3) Draw overlay
            overlay = frame.copy()
            cv2.putText(overlay, f"Vehicles: {vc}", (24, 48),
                        cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 255, 0), 3, cv2.LINE_AA)
            cv2.putText(overlay, f"Wait Time: {wt}s", (24, 96),
                        cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 0, 255), 3, cv2.LINE_AA)
            cv2.putText(overlay, f"Source: {os.path.basename(self.source)}", (24, 144),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 255, 255), 2, cv2.LINE_AA)

            # 4) Encode JPEG for MJPEG stream
            jpeg = self._encode_frame(overlay)

            # 5) Update shared state
            with self._lock:
                self.vehicle_count = vc
                self.wait_time = wt
                self.frame_index += 1
                self.last_updated = datetime.utcnow().isoformat() + "Z"
                if jpeg is not None:
                    self._last_jpeg = jpeg

            # 6) FPS control + calc
            now = time.time()
            frame_times.append(now)
            # keep last ~1s of timestamps to estimate fps
            frame_times = [t for t in frame_times if now - t <= 1.0]
            with self._lock:
                self.fps = float(len(frame_times))

            # Throttle to TARGET_FPS
            if TARGET_FPS > 0:
                elapsed = now - prev_time
                target = 1.0 / TARGET_FPS
                if elapsed < target:
                    time.sleep(target - elapsed)
                prev_time = time.time()

        # Cleanup
        if self._cap is not None:
            self._cap.release()

    def mjpeg_generator(self):
        boundary = b"--frame"
        while not self._stop.is_set():
            with self._lock:
                frame = self._last_jpeg
            if frame is None:
                time.sleep(0.01)
                continue

            yield boundary + b"\r\n"
            yield b"Content-Type: image/jpeg\r\n"
            yield b"Content-Length: " + str(len(frame)).encode() + b"\r\n\r\n"
            yield frame + b"\r\n"
            # small sleep to give clients breathing room (most browsers handle it fine)
            time.sleep(max(0.0, (1.0 / max(1, TARGET_FPS)) * 0.6))


# Create the processor
processor = VideoProcessor(DEFAULT_VIDEO_SOURCE)


# ---------------- Flask Routes ----------------

@app.route("/health")
def health():
    return jsonify({"status": "ok", "source": processor.source}), 200

@app.route("/stats")
def stats():
    with processor._lock:
        data = {
            "vehicle_count": processor.vehicle_count,
            "wait_time": processor.wait_time,
            "fps": processor.fps,
            "frame_index": processor.frame_index,
            "source": os.path.basename(processor.source),
            "last_updated": processor.last_updated,
        }
    return jsonify(data), 200

@app.route("/set_video", methods=["POST"])
def set_video():
    """
    Change the video source at runtime.
    Body: { "source": "path_or_url" }
    """
    payload = request.get_json(silent=True) or {}
    source = payload.get("source")
    if not source:
        return jsonify({"error": "missing 'source'"}), 400
    try:
        processor.set_source(source)
        return jsonify({"ok": True, "source": source}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/video_feed")
def video_feed():
    """
    MJPEG stream endpoint.
    Use <img src="http://localhost:5000/video_feed" />
    """
    return Response(processor.mjpeg_generator(),
                    mimetype="multipart/x-mixed-replace; boundary=frame")


# Graceful shutdown
@app.route("/shutdown", methods=["POST"])
def shutdown():
    processor.stop()
    func = request.environ.get("werkzeug.server.shutdown")
    if func is not None:
        func()
    return jsonify({"ok": True})


if __name__ == "__main__":
    # 0.0.0.0 lets your React dev server reach it
    app.run(host="0.0.0.0", port=5000, threaded=True)
