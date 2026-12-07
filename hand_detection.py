
import cv2
import mediapipe as mp
import time
import math
import pyautogui
import threading

# ---------------- CONFIGURATION ----------------

MODEL_PATH = "models/hand_landmarker.task"

PINCH_START = 0.05
PINCH_RELEASE = 0.07

SCROLL_THRESHOLD = 0.0008
SCROLL_AMOUNT = 50

PAUSE_HOLD_TIME = 0.4

pyautogui.PAUSE = 0

HAND_CONNECTIONS = [
    (0, 1), (1, 2), (2, 3), (3, 4),
    (0, 5), (5, 6), (6, 7), (7, 8),
    (5, 9), (9, 10), (10, 11), (11, 12),
    (9, 13), (13, 14), (14, 15), (15, 16),
    (13, 17), (17, 18), (18, 19), (19, 20),
    (0, 17)
]


# ---------------- OPEN PALM DETECTION ----------------

def is_finger_extended(hand, tip, pip):

    return hand[tip].y < hand[pip].y


def is_open_palm(hand):

    index_open = is_finger_extended(hand, 8, 6)
    middle_open = is_finger_extended(hand, 12, 10)
    ring_open = is_finger_extended(hand, 16, 14)
    pinky_open = is_finger_extended(hand, 20, 18)

    return (
        index_open and
        middle_open and
        ring_open and
        pinky_open
    )


# ---------------- HAND MODE FUNCTION ----------------

def run_hand_mode(stop_event=None):

    if stop_event is None:
        stop_event = threading.Event()

    print("Starting Hand Mode...")

    cap = cv2.VideoCapture(0)

    if not cap.isOpened():
        print("Webcam not detected!")
        return

    BaseOptions = mp.tasks.BaseOptions
    HandLandmarker = mp.tasks.vision.HandLandmarker
    HandLandmarkerOptions = mp.tasks.vision.HandLandmarkerOptions
    RunningMode = mp.tasks.vision.RunningMode

    options = HandLandmarkerOptions(
        base_options=BaseOptions(
            model_asset_path=MODEL_PATH
        ),
        running_mode=RunningMode.VIDEO,
        num_hands=2,
        min_hand_detection_confidence=0.5,
        min_hand_presence_confidence=0.5,
        min_tracking_confidence=0.5
    )

    pinching = False
    scrolling_enabled = True

    previous_y = None
    open_palm_start = None

    movement = "WAITING"

    try:

        with HandLandmarker.create_from_options(options) as landmarker:

            while cap.isOpened() and not stop_event.is_set():

                success, frame = cap.read()

                if not success:
                    break

                frame = cv2.flip(frame, 1)

                height, width, _ = frame.shape

                rgb_frame = cv2.cvtColor(
                    frame, cv2.COLOR_BGR2RGB
                )

                mp_image = mp.Image(
                    image_format=mp.ImageFormat.SRGB,
                    data=rgb_frame
                )

                timestamp = time.monotonic_ns() // 1_000_000

                result = landmarker.detect_for_video(
                    mp_image, timestamp
                )

                movement = "WAITING"

                if result.hand_landmarks:

                    hand = result.hand_landmarks[0]

                    points = []

                    for landmark in hand:

                        x = int(landmark.x * width)
                        y = int(landmark.y * height)

                        points.append((x, y))

                    # Draw hand connections

                    for start, end in HAND_CONNECTIONS:

                        cv2.line(
                            frame,
                            points[start],
                            points[end],
                            (0, 255, 0),
                            2
                        )

                    for point in points:

                        cv2.circle(
                            frame,
                            point,
                            5,
                            (0, 0, 255),
                            -1
                        )

                    # PINCH DETECTION

                    thumb = hand[4]
                    index = hand[8]

                    distance = math.sqrt(
                        (thumb.x - index.x) ** 2 +
                        (thumb.y - index.y) ** 2
                    )

                    if not pinching and distance < PINCH_START:

                        pinching = True
                        scrolling_enabled = True
                        previous_y = None

                    elif pinching and distance > PINCH_RELEASE:

                        pinching = False
                        previous_y = None

                    # OPEN PALM DETECTION

                    palm_open = is_open_palm(hand)

                    if palm_open:

                        if open_palm_start is None:

                            open_palm_start = time.monotonic()

                        elif (
                            time.monotonic() - open_palm_start
                            >= PAUSE_HOLD_TIME
                        ):

                            scrolling_enabled = False
                            pinching = False
                            previous_y = None

                    else:

                        open_palm_start = None

                    # SCROLLING

                    if pinching and scrolling_enabled:

                        current_y = hand[0].y

                        if previous_y is not None:

                            difference = current_y - previous_y

                            if difference < -SCROLL_THRESHOLD:

                                movement = "HAND MOVING UP"
                                pyautogui.scroll(SCROLL_AMOUNT)

                            elif difference > SCROLL_THRESHOLD:

                                movement = "HAND MOVING DOWN"
                                pyautogui.scroll(-SCROLL_AMOUNT)

                            else:

                                movement = "HAND STABLE"

                        previous_y = current_y

                    elif not scrolling_enabled:

                        movement = "SCROLLING PAUSED"

                    elif not pinching:

                        movement = "PINCH TO SCROLL"
                        previous_y = None

                    # DISPLAY STATUS

                    if scrolling_enabled:

                        status = "SCROLLING ENABLED"
                        status_color = (0, 255, 0)

                    else:

                        status = "SCROLLING PAUSED"
                        status_color = (0, 0, 255)

                    cv2.putText(
                        frame,
                        status,
                        (20, 40),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.8,
                        status_color,
                        2
                    )

                    cv2.putText(
                        frame,
                        movement,
                        (20, 80),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.7,
                        (255, 255, 0),
                        2
                    )

                    cv2.putText(
                        frame,
                        f"Pinch Distance: {distance:.3f}",
                        (20, 120),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.6,
                        (255, 255, 255),
                        2
                    )

                    cv2.line(
                        frame,
                        points[4],
                        points[8],
                        (255, 0, 0),
                        3
                    )

                else:

                    pinching = False
                    previous_y = None
                    open_palm_start = None

                    cv2.putText(
                        frame,
                        "NO HAND DETECTED",
                        (20, 40),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.8,
                        (0, 0, 255),
                        2
                    )

                cv2.imshow(
                    "Touchless Scrolling System - Hand Mode",
                    frame
                )

                if cv2.waitKey(1) & 0xFF == ord("q"):
                    break

    except Exception as error:

        print("Hand Mode error:", error)

    finally:

        cap.release()
        cv2.destroyAllWindows()

        print("Hand Mode stopped.")


# ---------------- RUN DIRECTLY ----------------

if __name__ == "__main__":

    run_hand_mode()
