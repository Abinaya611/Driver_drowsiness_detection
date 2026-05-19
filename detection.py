import mediapipe as mp
import numpy as np
import cv2
import math
from scipy.spatial import distance as dist

mp_face_mesh = mp.solutions.face_mesh
face_mesh = mp_face_mesh.FaceMesh(static_image_mode=False, max_num_faces=1)

# Eye and mouth indices
LEFT_EYE = [33, 160, 158, 133, 153, 144]
RIGHT_EYE = [362, 385, 387, 263, 373, 380]
MOUTH = [13, 14, 78, 308]

# Nose tip and landmarks for pose estimation
LANDMARK_IDS = [1, 33, 263, 61, 291, 199]  # nose, eyes, mouth corners, chin

def calculate_EAR(eye):
    A = dist.euclidean(eye[1], eye[5])
    B = dist.euclidean(eye[2], eye[4])
    C = dist.euclidean(eye[0], eye[3])
    return (A + B) / (2.0 * C)

def calculate_MAR(mouth):
    A = dist.euclidean(mouth[0], mouth[1])  # top-bottom
    B = dist.euclidean(mouth[2], mouth[3])  # side-side
    return A / B

def get_head_pose(landmarks, img_shape):
    h, w = img_shape[:2]
    image_points = np.array([
        (landmarks[1][0], landmarks[1][1]),     # Nose tip
        (landmarks[33][0], landmarks[33][1]),   # Left eye
        (landmarks[263][0], landmarks[263][1]), # Right eye
        (landmarks[61][0], landmarks[61][1]),   # Left mouth
        (landmarks[291][0], landmarks[291][1]), # Right mouth
        (landmarks[199][0], landmarks[199][1])  # Chin
    ], dtype='double')

    # 3D model points
    model_points = np.array([
        (0.0, 0.0, 0.0),         # Nose tip
        (-30.0, -30.0, -30.0),   # Left eye
        (30.0, -30.0, -30.0),    # Right eye
        (-30.0, 30.0, -30.0),    # Left mouth
        (30.0, 30.0, -30.0),     # Right mouth
        (0.0, 60.0, -30.0)       # Chin
    ])

    focal_length = w
    center = (w / 2, h / 2)
    camera_matrix = np.array([
        [focal_length, 0, center[0]],
        [0, focal_length, center[1]],
        [0, 0, 1]
    ], dtype='double')

    dist_coeffs = np.zeros((4, 1))
    success, rotation_vector, translation_vector = cv2.solvePnP(
        model_points, image_points, camera_matrix, dist_coeffs
    )

    # Convert to angles
    rmat, _ = cv2.Rodrigues(rotation_vector)
    angles, _, _, _, _, _ = cv2.RQDecomp3x3(rmat)
    pitch, yaw, roll = angles
    return pitch, yaw, roll

def detect_drowsiness(frame):
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = face_mesh.process(rgb)

    ear = 1.0
    mar = 0.0
    pitch = yaw = roll = 0
    alert_reason = None

    if results.multi_face_landmarks:
        h, w, _ = frame.shape
        mesh = results.multi_face_landmarks[0]
        landmarks = [(int(p.x * w), int(p.y * h)) for p in mesh.landmark]

        left_eye = [landmarks[i] for i in LEFT_EYE]
        right_eye = [landmarks[i] for i in RIGHT_EYE]
        mouth = [landmarks[i] for i in MOUTH]

        ear = (calculate_EAR(left_eye) + calculate_EAR(right_eye)) / 2.0
        mar = calculate_MAR(mouth)

        try:
            pitch, yaw, roll = get_head_pose(landmarks, frame.shape)
        except:
            pitch = yaw = roll = 0  # If solvePnP fails

        # Decision logic
        if ear < 0.19:
            alert_reason = "EAR"
        elif mar > 0.75:
            alert_reason = "MAR"
        elif abs(pitch) > 15 or abs(yaw) > 20 or abs(roll) > 20:
            alert_reason = "HEAD"

    return ear, mar, (pitch, yaw, roll), alert_reason 
    

