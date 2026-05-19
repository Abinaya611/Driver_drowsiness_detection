
import os
import tempfile
from gtts import gTTS
from playsound import playsound

def play_alert_sound(file_path):
    """Play buzzer/beep sound if file exists"""
    if os.path.exists(file_path):
        try:
            playsound(file_path, block=False)
        except Exception as e:
            print(f"[ERROR] Could not play sound: {e}")
    else:
        print(f"[INFO] Skipping buzzer sound ({file_path}) because file not found.")

def speak_message(message, lang="en"):
    """Convert text to speech and play immediately"""
    try:
        tts = gTTS(text=message, lang=lang)
        tmp_file = os.path.join(tempfile.gettempdir(), "tts_alert.mp3")
        tts.save(tmp_file)
        playsound(tmp_file, block=True)  # wait until finished
        os.remove(tmp_file)
    except Exception as e:
        print(f"[ERROR] TTS failed: {e}")

