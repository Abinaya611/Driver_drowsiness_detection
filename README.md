# Driver Drowsiness Detection with Safe Stop Assistance

A real-time AI-based Driver Drowsiness Detection System using Computer Vision, MediaPipe, OpenCV, GPS tracking, and OpenStreetMap integration.

The system detects:
- Eye closure
- Yawning
- Head tilt / nodding

When drowsiness is detected:
- Voice alerts are triggered
- Nearby safe stopping locations are suggested using OpenStreetMap (OSM)

---

## Features

- Real-time webcam monitoring
- Eye Aspect Ratio (EAR) based eye detection
- Mouth Aspect Ratio (MAR) based yawn detection
- Head pose estimation
- Voice alert system
- GPS integration
- Nearby safe stop recommendation using OSM
- Safe-stop caching to reduce API calls

---

## Technologies Used

- Python
- OpenCV
- MediaPipe
- Flask
- OpenStreetMap Overpass API
- HTML + JavaScript
- pyttsx3

---

## Project Structure

```bash
Drowsiness_OSM_Project/
│
├── main.py
├── detection.py
├── requirements.txt
│
├── modules/
│   ├── location_bridge.py
│   ├── traffic_guard.py
│   └── spot_assist_osm.py
│
├── utils/
│   └── audio_player.py
│
└── templates/
    └── gps_sender.html
```

---

## Installation

### 1. Clone Repository

```bash
git clone https://github.com/Abinaya611/Driver_drowsiness_detection.git
cd Driver_drowsiness_detection
```

### 2. Create Virtual Environment

```bash
python -m venv .venv
```

### 3. Activate Virtual Environment

#### Windows

```bash
.venv\Scripts\activate
```

### 4. Install Requirements

```bash
pip install -r requirements.txt
```

---

## Run the Project

### Start Main Application

```bash
python main.py
```

### Open GPS Sender

Open the `gps_sender.html` file in your browser and allow location access.

---

## How It Works

1. Webcam captures driver's face
2. MediaPipe detects facial landmarks
3. EAR, MAR, and head pose are calculated
4. If drowsiness is detected:
   - Voice alert is triggered
   - Nearby safe stop location is fetched from OSM
5. GPS coordinates are sent from browser to Flask server

---

## Future Improvements

- Mobile app integration
- SMS emergency alerts
- Driver fatigue analytics
- Cloud dashboard
- Deep learning model improvements

---

## Author

Abinaya K

---