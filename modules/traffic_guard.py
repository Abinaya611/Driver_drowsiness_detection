import time

class TrafficGuard:
    """
    Declares congestion when speed stays below `low_speed_kmh` for >= `hold_seconds`.
    Repeats a voice alert every `repeat_seconds` while still congested.
    """
    def __init__(self, speak_fn, low_speed_kmh=12.0, hold_seconds=20, repeat_seconds=15):
        self.speak = speak_fn
        self.low = float(low_speed_kmh)
        self.hold = int(hold_seconds)
        self.repeat = int(repeat_seconds)
        self._since = None
        self._last_spoken = 0.0

    def tick(self, speed_kmh: float):
        now = time.time()
        if speed_kmh is None:
            speed_kmh = 0.0

        if speed_kmh < self.low:
            self._since = self._since or now
            if (now - self._since) >= self.hold:
                if (now - self._last_spoken) >= self.repeat:
                    # Traffic congestion alert disabled - only nearby safe spot suggestions enabled
                    # self.speak("Traffic congestion detected. Stay alert and maintain safe distance.")
                    self._last_spoken = now
        else:
            self._since = None  # recovered from jam



