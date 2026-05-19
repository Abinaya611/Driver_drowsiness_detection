from flask import Flask, request, jsonify
from flask_cors import CORS
import time
from threading import Thread

# Shared state with the latest location fix
latest_fix = {
    "lat": None,        # float
    "lng": None,        # float
    "speed_kmh": 0.0,   # float
    "ts": 0.0           # unix timestamp
}

def create_app():
    app = Flask(__name__)
    CORS(app)  # ✅ Enable CORS globally

    @app.route("/loc", methods=["POST"])
    def loc():
        data = request.get_json(force=True, silent=True) or {}
        try:
            lat = float(data.get("lat"))
            lng = float(data.get("lng"))
        except (TypeError, ValueError):
            return jsonify(ok=False, error="Invalid lat/lng"), 400

        speed_kmh = 0.0
        try:
            speed_kmh = float(data.get("speed_kmh", 0.0))
        except (TypeError, ValueError):
            speed_kmh = 0.0

        latest_fix.update({
            "lat": lat,
            "lng": lng,
            "speed_kmh": speed_kmh,
            "ts": time.time()
        })

        print(f"[+] Location received: {latest_fix}")  # ✅ Debug log
        return jsonify(ok=True)

    @app.route("/loc", methods=["GET"])
    def get_loc():
        return jsonify(latest_fix)

    return app

def start_server(port=5055):
    """Run Flask server in background thread"""
    app = create_app()
    Thread(
        target=lambda: app.run(host="0.0.0.0", port=port, debug=False, use_reloader=False),
        daemon=True
    ).start()

if __name__ == "__main__":
    app = create_app()
    app.run(host="0.0.0.0", port=5055, debug=True)
