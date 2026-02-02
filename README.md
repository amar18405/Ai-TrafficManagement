🚦 Smart Traffic Management System (SIH)

A real-time smart traffic monitoring and control system that uses computer vision to detect vehicles from traffic video feeds and dynamically adjust traffic light wait times.
The system streams live annotated video and displays real-time traffic statistics on a React dashboard.

🧠 Problem Statement

Traditional traffic signal systems operate on fixed timers and fail to adapt to real-time traffic conditions, leading to congestion and inefficient traffic flow.

This project solves that problem by:

Detecting vehicles in real time

Dynamically adjusting traffic light wait times

Providing a live monitoring dashboard

✨ Features

🚗 Real-time vehicle detection (YOLOv8 / Google Vision API)

🎥 Live traffic video streaming (MJPEG)

⏱️ Adaptive traffic light timing

📊 Real-time traffic statistics dashboard

🌐 REST API based backend

⚛️ React-based frontend UI

🏗️ Tech Stack
Backend

Python

Flask

OpenCV

YOLOv8 (Ultralytics)

Google Cloud Vision API (optional)

NumPy

Frontend

React.js

HTML / CSS

Fetch API

📂 Project Structure
Smart-Traffic-System/
│
├── backend/
│   ├── app.py              # Flask server & video streaming
│   ├── traffic.py          # Vehicle detection & traffic logic
│   ├── requirements.txt
│   └── TrafficSIH.mp4      # Sample traffic video
│
├── frontend/
│   ├── src/
│   │   ├── App.js
│   │   ├── Dashboard.js
│   │   ├── TrafficStream.js
│   │   ├── TrafficStats.js
│   │   └── index.js
│   ├── package.json
│   └── package-lock.json
│
└── README.md

⚙️ How It Works

Backend reads traffic video frames using OpenCV

Vehicles are detected using:

YOLOv8 (local, offline) OR

Google Vision API (cloud-based)

Vehicle count is calculated per frame

Traffic light wait time is adjusted dynamically

Processed video is streamed to frontend

Frontend displays:

Live video feed

Vehicle count

Adaptive wait time

FPS and system stats

🚀 Getting Started
🔹 Prerequisites

Python 3.9+

Node.js 16+

npm

🔹 Backend Setup
cd backend
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt

(Optional) Set Google Vision API Key
export GOOGLE_VISION_API_KEY=your_api_key

Run Backend
python app.py


Backend runs at:

http://localhost:5000

🔹 Frontend Setup
cd frontend
npm install
npm start


Frontend runs at:

http://localhost:3000

🔌 API Endpoints
Endpoint	Method	Description
/health	GET	Backend health check
/stats	GET	Live traffic statistics
/video_feed	GET	Live MJPEG video stream
/set_video	POST	Change video source
/shutdown	POST	Graceful server shutdown
🖥️ Frontend Dashboard

Live Video Stream: Displays annotated traffic feed

Traffic Stats Panel:

Vehicle count

Adaptive wait time

FPS

Last updated timestamp

📈 Traffic Light Logic
If vehicle_count > threshold:
    reduce wait time
Else:
    use default wait time


(Current logic is threshold-based and can be upgraded to ML-based prediction.)

🔐 Security Notes

Do NOT hardcode API keys in source code

Use environment variables for sensitive credentials

.gitignore excludes node_modules and environment files

🚧 Future Improvements

WebSocket-based real-time updates

ML-based traffic prediction

Multi-camera support

Traffic analytics charts

Dockerized deployment

Cloud hosting (AWS / GCP)

🎯 Use Cases

Smart city traffic management

Adaptive traffic signal control

Traffic monitoring systems

SIH / academic projects

👨‍💻 Contributors

Amar Gupta
Bachelor of Technology – Computer Science Engineering

📜 License

This project is developed for academic and hackathon purposes.
