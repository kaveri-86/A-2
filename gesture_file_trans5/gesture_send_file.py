import cv2
import numpy as np
import mediapipe as mp
import pyautogui
import subprocess
import os
import tkinter as tk
from tkinter import filedialog
import socket

# Initialize MediaPipe Hands
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(min_detection_confidence=0.7, min_tracking_confidence=0.7)
mp_draw = mp.solutions.drawing_utils

cap = cv2.VideoCapture(0)

file_selected = None
file_picker_open = False
server_started = False

# Get screen size for cursor mapping
screen_w, screen_h = pyautogui.size()

def get_local_ip():
    """Get the local IP address of the laptop."""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except:
        return "localhost"

def pick_file():
    """Open file dialog to choose any file."""
    global file_selected, file_picker_open
    root = tk.Tk()
    root.withdraw()
    file_selected = filedialog.askopenfilename(
        title="Select a file to share",
        filetypes=[("All files", "*.*")]
    )
    root.destroy()
    if file_selected:
        print(f"📂 File selected: {file_selected}")
    file_picker_open = False

while True:
    ret, frame = cap.read()
    if not ret:
        break

    # Flip horizontally for natural movement
    frame = cv2.flip(frame, 1)
    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    result = hands.process(frame_rgb)

    if result.multi_hand_landmarks:
        for handLms in result.multi_hand_landmarks:
            mp_draw.draw_landmarks(frame, handLms, mp_hands.HAND_CONNECTIONS)

            # Get index & thumb positions
            h, w, _ = frame.shape
            index_finger = handLms.landmark[mp_hands.HandLandmark.INDEX_FINGER_TIP]
            thumb_finger = handLms.landmark[mp_hands.HandLandmark.THUMB_TIP]

            i_x, i_y = int(index_finger.x * w), int(index_finger.y * h)
            t_x, t_y = int(thumb_finger.x * w), int(thumb_finger.y * h)

            # Move cursor based on index finger position
            cursor_x = np.interp(index_finger.x, [0, 1], [0, screen_w])
            cursor_y = np.interp(index_finger.y, [0, 1], [0, screen_h])
            pyautogui.moveTo(cursor_x, cursor_y)

            # Distance between index & thumb
            distance = np.linalg.norm([t_x - i_x, t_y - i_y])

            # 📌 Pinch gesture → Open file picker
            if distance < 40 and not file_picker_open and not file_selected:
                print("📌 Pinch detected - Opening file picker...")
                file_picker_open = True
                pick_file()

            # 🖐 Open hand → Start file server
            if distance > 100 and file_selected and not server_started:
                print("📤 Open hand detected - Starting file server...")
                os.environ["SHARE_FILE_PATH"] = file_selected
                subprocess.Popen(["python", "file_server.py"])
                ip = get_local_ip()
                print(f"📡 File server running at: http://{ip}:5000")
                print("📲 Open this link on your phone to view/download the file.")
                server_started = True

    cv2.imshow("Gesture Detection", frame)
    if cv2.waitKey(1) & 0xFF == 27:
        break

cap.release()
cv2.destroyAllWindows()
