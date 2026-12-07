
import cv2
import mediapipe as mp
import time
import math
import pyautogui

# =====================================================
# TOUCHLESS SCROLLING SYSTEM
# Hand Mode + Blink Mode
# =====================================================

pyautogui.PAUSE = 0

# ---------------- HAND MODE CONFIGURATION ----------------

HAND_MODEL_PATH = "models/hand_landmarker.task"

PINCH_START = 0.05
PINCH_RELEASE = 0.07

SCROLL_THRESHOLD = 0.0008
HAND_SCROLL_AMOUNT = 8

PAUSE_HOLD_TIME = 0.4

HAND_CONNECTIONS = [
    (0, 1), (1, 2), (2, 3), (3, 4),
    (0, 5), (5, 6), (6, 7), (7, 8),
    (5, 9), (9, 10), (10, 11), (11, 12),
    (9, 13), (13, 14), (14, 15), (15, 16),
    (13, 17), (17, 18), (18, 19), (19, 20),
    (0, 17)
]

# ---------------- BLINK MODE CONFIGURATION ----------------

FACE_MODEL_PATH = "models/face_landmarker.task"

EAR_THRESHOLD = 0.20
MIN_BLINK_DURATION = 0.06

DOUBLE_BLINK_WINDOW = 0.45
BLINK_SCROLL_AMOUNT = 60

LEFT_EYE = [362, 385, 387, 263, 373, 380]
RIGHT_EYE = [33, 160, 158, 133, 153, 144]


# =====================================================
# COMMON FUNCTIONS
# =====================================================

def start_camera():

    cap = cv2.VideoCapture(0)

    if not cap.isOpened():
        print("Unable to open webcam.")
        return None

    return cap


def calculate_distance(p1, p2):

    return math.sqrt(
        (p1.x - p2.x) ** 2 +
        (p1.y - p2.y) ** 2
    )


# =====================================================
# HAND MODE FUNCTIONS
# =====================================================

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


def run_hand_mode():

    print("\nStarting Hand Mode...")

    cap = start_camera()

    if cap is None:
        return

    BaseOptions = mp.tasks.BaseOptions
    HandLandmarker = mp.tasks.vision.HandLandmarker
    HandLandmarkerOptions = mp.tasks.vision.HandLandmarkerOptions
    RunningMode = mp.tasks.vision.RunningMode

    options = HandLandmarkerOptions(
        base_options=BaseOptions(
            model_asset_path=HAND_MODEL_PATH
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
    status = "READY"

    try:

        with HandLandmarker.create_from_options(options) as landmarker:

            while cap.isOpened():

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

                    distance = calculate_distance(
                        thumb, index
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

                                pyautogui.scroll(
                                    HAND_SCROLL_AMOUNT
                                )

                            elif difference > SCROLL_THRESHOLD:

                                movement = "HAND MOVING DOWN"

                                pyautogui.scroll(
                                    -HAND_SCROLL_AMOUNT
                                )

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
                    "Touchless Scrolling - Hand Mode",
                    frame
                )

                if cv2.waitKey(1) & 0xFF == ord("q"):
                    break

    finally:

        cap.release()
        cv2.destroyAllWindows()

        print("Hand Mode stopped.")


# =====================================================
# BLINK MODE FUNCTIONS
# =====================================================

def calculate_ear(landmarks, eye_indices):

    p1 = landmarks[eye_indices[0]]
    p2 = landmarks[eye_indices[1]]
    p3 = landmarks[eye_indices[2]]
    p4 = landmarks[eye_indices[3]]
    p5 = landmarks[eye_indices[4]]
    p6 = landmarks[eye_indices[5]]

    vertical_1 = calculate_distance(p2, p6)
    vertical_2 = calculate_distance(p3, p5)

    horizontal = calculate_distance(p1, p4)

    ear = (
        vertical_1 + vertical_2
    ) / (2.0 * horizontal)

    return ear


def run_blink_mode():

    print("\nStarting Blink Mode...")

    cap = start_camera()

    if cap is None:
        return

    BaseOptions = mp.tasks.BaseOptions
    FaceLandmarker = mp.tasks.vision.FaceLandmarker
    FaceLandmarkerOptions = mp.tasks.vision.FaceLandmarkerOptions
    RunningMode = mp.tasks.vision.RunningMode

    options = FaceLandmarkerOptions(
        base_options=BaseOptions(
            model_asset_path=FACE_MODEL_PATH
        ),
        running_mode=RunningMode.VIDEO,
        num_faces=1
    )

    eyes_closed = False
    closed_start_time = None

    blink_count = 0
    pending_blink_time = None

    action_text = "WAITING FOR BLINK"

    try:

        with FaceLandmarker.create_from_options(options) as landmarker:

            while cap.isOpened():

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

                current_time = time.monotonic()

                status = "NO FACE DETECTED"

                # FACE DETECTION

                if result.face_landmarks:

                    landmarks = result.face_landmarks[0]

                    left_ear = calculate_ear(
                        landmarks, LEFT_EYE
                    )

                    right_ear = calculate_ear(
                        landmarks, RIGHT_EYE
                    )

                    ear = (left_ear + right_ear) / 2.0

                    # Draw eye landmarks

                    for index in LEFT_EYE + RIGHT_EYE:

                        x = int(landmarks[index].x * width)
                        y = int(landmarks[index].y * height)

                        cv2.circle(
                            frame,
                            (x, y),
                            3,
                            (0, 255, 0),
                            -1
                        )

                    # BLINK DETECTION

                    if ear < EAR_THRESHOLD:

                        if not eyes_closed:

                            eyes_closed = True
                            closed_start_time = current_time

                        status = "EYES CLOSED"

                    else:

                        if eyes_closed:

                            closed_duration = (
                                current_time - closed_start_time
                            )

                            if closed_duration >= MIN_BLINK_DURATION:

                                blink_count += 1

                                # FIRST BLINK

                                if pending_blink_time is None:

                                    pending_blink_time = current_time

                                    action_text = (
                                        "BLINK DETECTED - WAITING"
                                    )

                                # SECOND BLINK

                                elif (
                                    current_time - pending_blink_time
                                    <= DOUBLE_BLINK_WINDOW
                                ):

                                    pyautogui.scroll(
                                        BLINK_SCROLL_AMOUNT
                                    )

                                    action_text = (
                                        "DOUBLE BLINK - SCROLL UP"
                                    )

                                    pending_blink_time = None

                                else:

                                    pyautogui.scroll(
                                        -BLINK_SCROLL_AMOUNT
                                    )

                                    action_text = (
                                        "SINGLE BLINK - SCROLL DOWN"
                                    )

                                    pending_blink_time = current_time

                            eyes_closed = False
                            closed_start_time = None

                        status = "EYES OPEN"

                    # DISPLAY EAR

                    cv2.putText(
                        frame,
                        f"EAR: {ear:.3f}",
                        (20, 40),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.8,
                        (255, 255, 255),
                        2
                    )

                    cv2.putText(
                        frame,
                        status,
                        (20, 80),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.8,
                        (0, 255, 0) if status == "EYES OPEN"
                        else (0, 0, 255),
                        2
                    )

                    cv2.putText(
                        frame,
                        f"Blink Count: {blink_count}",
                        (20, 120),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.8,
                        (255, 255, 0),
                        2
                    )

                else:

                    eyes_closed = False
                    closed_start_time = None

                # SINGLE BLINK PROCESSING

                if (
                    pending_blink_time is not None
                    and current_time - pending_blink_time
                    > DOUBLE_BLINK_WINDOW
                ):

                    pyautogui.scroll(
                        -BLINK_SCROLL_AMOUNT
                    )

                    action_text = (
                        "SINGLE BLINK - SCROLL DOWN"
                    )

                    pending_blink_time = None

                # DISPLAY ACTION

                cv2.putText(
                    frame,
                    action_text,
                    (20, 165),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.65,
                    (0, 255, 255),
                    2
                )

                cv2.imshow(
                    "Touchless Scrolling - Blink Mode",
                    frame
                )

                if cv2.waitKey(1) & 0xFF == ord("q"):
                    break

    finally:

        cap.release()
        cv2.destroyAllWindows()

        print("Blink Mode stopped.")


# =====================================================
# MAIN MENU
# =====================================================

def main():

    while True:

        print("\n======================================")
        print("      TOUCHLESS SCROLLING SYSTEM")
        print("======================================")

        print("\n1. Hand Mode")
        print("2. Blink Mode")
        print("Q. Exit")

        choice = input("\nSelect your mode: ").strip().lower()

        if choice == "1":

            run_hand_mode()

        elif choice == "2":

            run_blink_mode()

        elif choice == "q":

            print("\nThank you for using Touchless Scrolling!")
            break

        else:

            print("\nInvalid choice. Please select 1, 2 or Q.")


if __name__ == "__main__":
    main()
