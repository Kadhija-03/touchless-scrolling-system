
import cv2
import mediapipe as mp
import time
import math
import threading
import pyautogui

pyautogui.PAUSE = 0

# ---------------- CONFIGURATION ----------------

MODEL_PATH = "models/face_landmarker.task"

EAR_THRESHOLD = 0.20
MIN_BLINK_DURATION = 0.06
DOUBLE_BLINK_WINDOW = 0.45
SCROLL_AMOUNT = 100

# Eye landmark indices
LEFT_EYE = [362, 385, 387, 263, 373, 380]
RIGHT_EYE = [33, 160, 158, 133, 153, 144]


# ---------------- EAR CALCULATION ----------------

def calculate_ear(landmarks, eye_indices):
    points = []

    for index in eye_indices:
        point = landmarks[index]
        points.append((point.x, point.y))

    vertical_1 = math.dist(points[1], points[5])
    vertical_2 = math.dist(points[2], points[4])
    horizontal = math.dist(points[0], points[3])

    if horizontal == 0:
        return 0

    ear = (vertical_1 + vertical_2) / (2.0 * horizontal)

    return ear


# ---------------- BLINK MODE ----------------

def run_blink_mode(stop_event=None):

    if stop_event is None:
        stop_event = threading.Event()

    cap = None
    landmarker = None

    try:
        # Initialize MediaPipe Face Landmarker
        BaseOptions = mp.tasks.BaseOptions
        FaceLandmarker = mp.tasks.vision.FaceLandmarker
        FaceLandmarkerOptions = mp.tasks.vision.FaceLandmarkerOptions
        RunningMode = mp.tasks.vision.RunningMode

        options = FaceLandmarkerOptions(
            base_options=BaseOptions(
                model_asset_path=MODEL_PATH
            ),
            running_mode=RunningMode.VIDEO,
            num_faces=1
        )

        landmarker = FaceLandmarker.create_from_options(options)

        # Open webcam
        cap = cv2.VideoCapture(0)

        if not cap.isOpened():
            print("Error: Could not open webcam.")
            return

        eyes_closed = False
        blink_start_time = None
        pending_blink_time = None

        print("Blink Mode Started")
        print("Press Q or use the GUI Stop button to exit.")

        while cap.isOpened() and not stop_event.is_set():

            success, frame = cap.read()

            if not success:
                print("Could not read webcam frame.")
                break

            frame = cv2.flip(frame, 1)

            rgb_frame = cv2.cvtColor(
                frame,
                cv2.COLOR_BGR2RGB
            )

            mp_image = mp.Image(
                image_format=mp.ImageFormat.SRGB,
                data=rgb_frame
            )

            timestamp_ms = int(time.monotonic() * 1000)

            result = landmarker.detect_for_video(
                mp_image,
                timestamp_ms
            )

            current_time = time.time()

            status_text = "Eyes Open"

            if result.face_landmarks:

                landmarks = result.face_landmarks[0]

                left_ear = calculate_ear(
                    landmarks,
                    LEFT_EYE
                )

                right_ear = calculate_ear(
                    landmarks,
                    RIGHT_EYE
                )

                average_ear = (left_ear + right_ear) / 2.0

                # Check whether eyes are closed
                if average_ear < EAR_THRESHOLD:

                    status_text = "Eyes Closed"

                    if not eyes_closed:
                        eyes_closed = True
                        blink_start_time = current_time

                else:

                    if eyes_closed:

                        blink_duration = (
                            current_time - blink_start_time
                        )

                        eyes_closed = False
                        blink_start_time = None

                        # Count only valid blinks
                        if blink_duration >= MIN_BLINK_DURATION:

                            if pending_blink_time is None:

                                pending_blink_time = current_time

                            elif (
                                current_time - pending_blink_time
                                <= DOUBLE_BLINK_WINDOW
                            ):

                                # Double blink: scroll up
                                pyautogui.scroll(SCROLL_AMOUNT)

                                print("Double Blink - Scroll Up")

                                pending_blink_time = None

                            else:

                                # Previous blink was a single blink
                                pyautogui.scroll(-SCROLL_AMOUNT)

                                print("Single Blink - Scroll Down")

                                pending_blink_time = current_time

                # Wait for the double-blink window to expire
                if (
                    pending_blink_time is not None
                    and current_time - pending_blink_time
                    > DOUBLE_BLINK_WINDOW
                ):

                    # Single blink: scroll down
                    pyautogui.scroll(-SCROLL_AMOUNT)

                    print("Single Blink - Scroll Down")

                    pending_blink_time = None

                cv2.putText(
                    frame,
                    f"EAR: {average_ear:.3f}",
                    (30, 40),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (255, 255, 0),
                    2
                )

            else:
                status_text = "Face Not Detected"

            cv2.putText(
                frame,
                status_text,
                (30, 80),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (0, 255, 0),
                2
            )

            cv2.imshow("Blink Detection", frame)

            if cv2.waitKey(1) & 0xFF == ord("q"):
                stop_event.set()
                break

    except Exception as error:
        print("Blink Mode Error:", error)

    finally:

        if cap is not None:
            cap.release()

        if landmarker is not None:
            landmarker.close()

        cv2.destroyAllWindows()

        print("Blink Mode Stopped")


# ---------------- DIRECT EXECUTION ----------------

if __name__ == "__main__":
    run_blink_mode()
