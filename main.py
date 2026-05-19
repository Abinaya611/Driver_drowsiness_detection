import cv2
import time
import requests
from detection import detect_drowsiness
from utils.audio_player import speak_message  # removed play_alert_sound

# GPS bridge
from modules.location_bridge import start_server, latest_fix
from modules.traffic_guard import TrafficGuard

# -------- Thresholds --------
EYE_AR_THRESH = 0.17
EYE_AR_CONSEC_FRAMES = 20   # stronger filter

MAR_THRESH = 0.70
MAR_CONSEC_FRAMES = 15      # avoid false yawns

HEAD_CONSEC_FRAMES = 18     # require more persistence


TILT_THRESHOLDS = {
    "pitch_forward": 30,   # allow more forward nod before alert
    "pitch_backward": -20,
    "yaw_side": 45,
    "roll_side": 40
}


# -------- Counters & timers --------
EAR_COUNTER = 0
MAR_COUNTER = 0
HEAD_COUNTER = 0
last_alert_time = {"EAR": 0, "MAR": 0, "HEAD": 0}
ALERT_COOLDOWN = 10  # seconds per alert type
LAST_SAFE_SPOT = None
LAST_SAFE_SPOT_TIME = 0
SAFE_SPOT_CACHE_SECONDS = 60


def find_nearest_spot_osm(lat, lng, radius=5000, retry=True):

    overpass_url = "https://overpass-api.de/api/interpreter"

    query = f"""
    [out:json];
    (
      node["amenity"="parking"](around:{radius},{lat},{lng});
      node["amenity"="fuel"](around:{radius},{lat},{lng});
      node["highway"="rest_area"](around:{radius},{lat},{lng});
      node["amenity"="restaurant"](around:{radius},{lat},{lng});
      node["amenity"="cafe"](around:{radius},{lat},{lng});
      node["tourism"="motel"](around:{radius},{lat},{lng});
    );
    out center 1;
    """

    try:
        headers = {
            "User-Agent": "DrowsinessDetectionApp/1.0"
        }

        resp = requests.post(
            overpass_url,
            data=query,
            headers=headers,
            timeout=15
        )

        resp.raise_for_status()

        data = resp.json()

        print(f"[DEBUG] OSM elements found: {len(data.get('elements', []))}")

        if not data.get("elements"):
            return None

        el = data["elements"][0]

        tags = el.get("tags", {})

        name = (
            tags.get("name")
            or tags.get("amenity")
            or tags.get("highway")
            or tags.get("tourism")
            or "Unnamed safe spot"
        )

        from math import radians, sin, cos, sqrt, atan2

        R = 6371.0

        dlat = radians(el["lat"] - lat)
        dlon = radians(el["lon"] - lng)

        a = (
            sin(dlat / 2) ** 2
            + cos(radians(lat))
            * cos(radians(el["lat"]))
            * sin(dlon / 2) ** 2
        )

        c = 2 * atan2(sqrt(a), sqrt(1 - a))

        dist_km = R * c

        return {
            "name": name,
            "lat": el["lat"],
            "lon": el["lon"],
            "dist_km": dist_km
        }

    except Exception as e:
        print(f"[WARN] OSM query error: {e}")
        return None


def trigger_alert(reason, message):
    """Speak + optional safe-stop suggestion"""

    global LAST_SAFE_SPOT, LAST_SAFE_SPOT_TIME

    speak_message(message)
    print(f"[ALERT] {message}")

    lat, lng = latest_fix.get("lat"), latest_fix.get("lng")

    if lat and lng:

        current_time = time.time()

        # Use cached result if recent
        if (
            LAST_SAFE_SPOT is not None and
            current_time - LAST_SAFE_SPOT_TIME < SAFE_SPOT_CACHE_SECONDS
        ):
            spot = LAST_SAFE_SPOT
            print("[INFO] Using cached safe stop.")

        else:
            spot = find_nearest_spot_osm(lat, lng, radius=5000)

            if spot:
                LAST_SAFE_SPOT = spot
                LAST_SAFE_SPOT_TIME = current_time

        if spot:
            msg = (
                f"Nearest safe stop is {spot['name']}, "
                f"about {spot['dist_km']:.1f} kilometers away."
            )

            speak_message(msg)
            print(f"[INFO] {msg}")

        else:
            msg = "No nearby safe stop found. Please pull over safely."

            speak_message(msg)
            print(f"[INFO] {msg}")

    else:
        print("[INFO] GPS not available for safe stop suggestion.")

def main():
    global EAR_COUNTER, MAR_COUNTER, HEAD_COUNTER, last_alert_time

    # ✅ Start GPS Flask bridge
    start_server(5055)
    print("✅ GPS server started on port 5055")

    # ✅ Traffic guard
    traffic = TrafficGuard(
        speak_fn=speak_message,
        low_speed_kmh=12.0,
        hold_seconds=20,
        repeat_seconds=15
    )

    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("❌ Error: Camera not accessible.")
        return

    print("✅ Camera opened. Press 'q' to exit.")
    print("Send GPS data via POST → http://127.0.0.1:5055/loc")

    last_tick = time.time()

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        # --- Drowsiness metrics ---
        ear, mar, (pitch, yaw, roll), alert_reason = detect_drowsiness(frame)

        is_tilt_drowsy = (
            pitch > TILT_THRESHOLDS["pitch_forward"] or
            pitch < TILT_THRESHOLDS["pitch_backward"] or
            abs(yaw) > TILT_THRESHOLDS["yaw_side"] or
            abs(roll) > TILT_THRESHOLDS["roll_side"]
        )

        # --- Overlay for debug ---
        cv2.putText(
            frame,
            f"EAR:{ear:.3f} MAR:{mar:.3f} P:{pitch:.1f} Y:{yaw:.1f} R:{roll:.1f}",
            (10, 25),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (0, 255, 0),
            2
        )

        # --- Traffic check (~1s) ---
        now = time.time()
        if now - last_tick >= 1.0:
            speed = latest_fix.get("speed_kmh") or 0.0
            traffic.tick(speed)
            last_tick = now

        # --- Update counters ---
        EAR_COUNTER = EAR_COUNTER + 1 if ear < EYE_AR_THRESH else 0
        MAR_COUNTER = MAR_COUNTER + 1 if mar > MAR_THRESH else 0
        HEAD_COUNTER = HEAD_COUNTER + 1 if is_tilt_drowsy else 0

        # --- Trigger alerts ---
        if EAR_COUNTER >= EYE_AR_CONSEC_FRAMES and now - last_alert_time["EAR"] > ALERT_COOLDOWN:
            print("[ALERT] Eye drowsiness detected!")
            trigger_alert("EAR", "Your eyes look tired. Please take a break.")
            last_alert_time["EAR"] = now
            EAR_COUNTER = 0

        if MAR_COUNTER >= MAR_CONSEC_FRAMES and now - last_alert_time["MAR"] > ALERT_COOLDOWN:
            print("[ALERT] Yawn detected!")
            trigger_alert("MAR", "You seem to be yawning. Consider resting soon.")
            last_alert_time["MAR"] = now
            MAR_COUNTER = 0

        if HEAD_COUNTER >= HEAD_CONSEC_FRAMES and now - last_alert_time["HEAD"] > ALERT_COOLDOWN:
            print("[ALERT] Head tilt drowsiness detected!")
            trigger_alert("HEAD", "Your head is nodding or tilting. Please stay alert.")
            last_alert_time["HEAD"] = now
            HEAD_COUNTER = 0

        # --- Show feed ---
        cv2.imshow("Drowsiness Detection + OSM", frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
