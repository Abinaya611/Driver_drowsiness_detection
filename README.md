# Drowsiness_OSM_Project

Smart Driver Drowsiness Detection + OSM Integration (Free & Safe).

## Structure
- `detection.py` → EAR, MAR, head-pose detection (MediaPipe).
- `main.py` → main loop combining drowsiness detection with:
  - Real-time traffic jam alerts (speed-based).
  - Safe pull-over spot suggestions (OSM Overpass).
- `modules/` → helper modules:
  - `location_bridge.py` → Flask GPS receiver (phone → laptop).
  - `traffic_guard.py` → continuous traffic jam alert system.
  - `spot_assist_osm.py` → OSM Overpass query for nearest safe stop.
- `utils/audio_player.py` → TTS + sound alerts.
- `audio_alerts/` → put a `buzzer.wav` here (for drowsiness alert).
- `geoloc_sender.html` → open on phone browser to send GPS to laptop (no internet/billing).

## How to Run
1. Install dependencies:
   ```bash
   pip install flask requests opencv-python mediapipe pyttsx3 simpleaudio
   ```

2. Run the system:
   ```bash
   python main.py
   ```

3. On your phone (same Wi-Fi as laptop):
   - Open `geoloc_sender.html` in browser.
   - Enter laptop IP + port (5055), press Start.
   - Keep page open → GPS streams to laptop.

4. The app now:
   - Detects drowsiness (eyes, yawns, head nods).
   - Alerts continuously during traffic jams.
   - Suggests nearest safe stop (fuel/parking) via OSM.
