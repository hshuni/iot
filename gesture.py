import time
import json
import urllib.request

URL = "http://192.168.137.1:7579/Mobius/SmartHome"

commands = {
    1: "LIGHT_ON",
    2: "LIGHT_OFF",
    3: "DOOR_OPEN",
    4: "DOOR_CLOSE"
}

previous = None
started = time.monotonic()
sent = False

def send_data(container, value):
    data = json.dumps({
        "m2m:cin": {"con": str(value)}
    }).encode()

    req = urllib.request.Request(
        URL + "/" + container,
        data=data,
        headers={
            "X-M2M-Origin": "SSmartHome",
            "X-M2M-RI": str(time.time_ns()),
            "Content-Type": "application/json;ty=4"
        },
        method="POST"
    )

    with urllib.request.urlopen(req, timeout=3) as r:
        print(container, value, r.status)

import cv2
import mediapipe as mp

from mediapipe.tasks import python
from mediapipe.tasks.python import vision

options = vision.HandLandmarkerOptions(
    base_options=python.BaseOptions(
        model_asset_path="hand_landmarker.task"
    ),
    num_hands=1,
    min_hand_detection_confidence=0.5
)

detector = vision.HandLandmarker.create_from_options(options)

cap = cv2.VideoCapture(0)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        break

    frame = cv2.flip(frame, 1)
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    image = mp.Image(
        image_format=mp.ImageFormat.SRGB,
        data=rgb
    )

    result = detector.detect(image)
    gesture = "No hand"
    count = None

    for hand in result.hand_landmarks:
        h, w = frame.shape[:2]

        for point in hand:
            x = int(point.x * w)
            y = int(point.y * h)
            cv2.circle(frame, (x, y), 4, (0, 255, 0), -1)

        count = 0

        for tip in [8, 12, 16, 20]:
            if hand[tip].y < hand[tip - 2].y:
                count += 1

        gesture = str(count) + " fingers"

    now = time.monotonic()

    if count != previous:
        previous = count
        started = now
        sent = False

    elapsed = now - started

    if count in commands:
        command = commands[count]
        gesture = f"{command} {min(elapsed, 2):.1f}/2s"

        if elapsed >= 2 and not sent:
            sent = True
            try:
                send_data("gesture", count)
                send_data("duration", round(elapsed, 2))
                send_data("command", command)
                print("SUCCESS:", command)
            except Exception as e:
                print("SEND ERROR:", e)

    cv2.putText(frame, gesture, (20, 50),
                cv2.FONT_HERSHEY_SIMPLEX,
                1, (0, 255, 0), 2)

    cv2.imshow("SmartHome Gesture", frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cap.release()
detector.close()
cv2.destroyAllWindows()
