
import customtkinter as ctk
import threading

from hand_detection import run_hand_mode
from blink_detection import run_blink_mode


# ==================================================
# CONFIGURATION
# ==================================================

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

BG_COLOR = "#101827"
CARD_COLOR = "#1B293B"
ACCENT_COLOR = "#3B82F6"
TEXT_COLOR = "#F1F5F9"
MUTED_COLOR = "#94A3B8"
GREEN_COLOR = "#22C55E"
RED_COLOR = "#DC4545"


# ==================================================
# APPLICATION WINDOW
# ==================================================

app = ctk.CTk()

app.title("Touchless Scrolling System")
app.geometry("1000x760")
app.resizable(False, False)
app.configure(fg_color=BG_COLOR)

active_mode = None
active_stop_event = None
closing = False


# ==================================================
# HEADER
# ==================================================

header = ctk.CTkFrame(
    app,
    fg_color="transparent"
)
header.pack(fill="x", padx=40, pady=(20, 5))

logo = ctk.CTkLabel(
    header,
    text="◉",
    font=("Arial", 34, "bold"),
    text_color=ACCENT_COLOR
)
logo.pack()

title = ctk.CTkLabel(
    header,
    text="TOUCHLESS SCROLLING",
    font=("Arial", 28, "bold"),
    text_color=TEXT_COLOR
)
title.pack(pady=3)

subtitle = ctk.CTkLabel(
    header,
    text="A hands-free way to control your computer",
    font=("Arial", 14),
    text_color=MUTED_COLOR
)
subtitle.pack()


# ==================================================
# STATUS PANEL
# ==================================================

status_panel = ctk.CTkFrame(
    app,
    fg_color="#172337",
    corner_radius=12,
    height=48
)

status_panel.pack(
    fill="x",
    padx=100,
    pady=(15, 15)
)

status_panel.pack_propagate(False)

status_dot = ctk.CTkLabel(
    status_panel,
    text="●",
    font=("Arial", 16),
    text_color=GREEN_COLOR
)
status_dot.pack(side="left", padx=(20, 10))

message = ctk.CTkLabel(
    status_panel,
    text="SYSTEM READY | Select a mode to get started",
    font=("Arial", 13, "bold"),
    text_color=TEXT_COLOR
)
message.pack(side="left")


# ==================================================
# MODE CARDS CONTAINER
# ==================================================

cards_frame = ctk.CTkFrame(
    app,
    fg_color="transparent"
)

cards_frame.pack(
    fill="x",
    padx=55,
    pady=5
)

cards_frame.grid_columnconfigure(0, weight=1)
cards_frame.grid_columnconfigure(1, weight=1)


# ==================================================
# HAND MODE CARD
# ==================================================

hand_card = ctk.CTkFrame(
    cards_frame,
    fg_color=CARD_COLOR,
    corner_radius=18,
    border_width=1,
    border_color="#30445F",
    height=390
)

hand_card.grid(
    row=0,
    column=0,
    padx=12,
    pady=5,
    sticky="nsew"
)

hand_card.grid_propagate(False)


hand_icon = ctk.CTkLabel(
    hand_card,
    text="✋",
    font=("Arial", 48)
)
hand_icon.pack(pady=(20, 5))


hand_title = ctk.CTkLabel(
    hand_card,
    text="HAND GESTURE MODE",
    font=("Arial", 19, "bold"),
    text_color=TEXT_COLOR
)
hand_title.pack(pady=5)


hand_subtitle = ctk.CTkLabel(
    hand_card,
    text="Control scrolling with your hand",
    font=("Arial", 13),
    text_color=MUTED_COLOR
)
hand_subtitle.pack(pady=(0, 12))


hand_features = ctk.CTkLabel(
    hand_card,
    text=(
        "Move hand up or down to scroll\n\n"
        "Pinch fingers to resume\n\n"
        "Hold open palm to pause"
    ),
    font=("Arial", 14),
    text_color=TEXT_COLOR,
    justify="center"
)
hand_features.pack(pady=8)


hand_start_button = ctk.CTkButton(
    hand_card,
    text="START HAND MODE",
    height=40,
    width=220,
    corner_radius=10,
    font=("Arial", 14, "bold"),
    fg_color=ACCENT_COLOR,
    hover_color="#2563EB",
    command=lambda: start_mode("hand")
)
hand_start_button.pack(pady=(15, 7))


hand_stop_button = ctk.CTkButton(
    hand_card,
    text="STOP HAND MODE",
    height=36,
    width=220,
    corner_radius=10,
    font=("Arial", 13, "bold"),
    fg_color=RED_COLOR,
    hover_color="#B91C1C",
    state="disabled",
    command=lambda: stop_mode("hand")
)
hand_stop_button.pack(pady=5)


# ==================================================
# BLINK MODE CARD
# ==================================================

blink_card = ctk.CTkFrame(
    cards_frame,
    fg_color=CARD_COLOR,
    corner_radius=18,
    border_width=1,
    border_color="#30445F",
    height=390
)

blink_card.grid(
    row=0,
    column=1,
    padx=12,
    pady=5,
    sticky="nsew"
)

blink_card.grid_propagate(False)


blink_icon = ctk.CTkLabel(
    blink_card,
    text="👁",
    font=("Arial", 48)
)
blink_icon.pack(pady=(20, 5))


blink_title = ctk.CTkLabel(
    blink_card,
    text="EYE BLINK MODE",
    font=("Arial", 19, "bold"),
    text_color=TEXT_COLOR
)
blink_title.pack(pady=5)


blink_subtitle = ctk.CTkLabel(
    blink_card,
    text="Control scrolling with your eyes",
    font=("Arial", 13),
    text_color=MUTED_COLOR
)
blink_subtitle.pack(pady=(0, 12))


blink_features = ctk.CTkLabel(
    blink_card,
    text=(
        "Single blink to scroll down\n\n"
        "Double blink to scroll up\n\n"
        "Face tracking using webcam"
    ),
    font=("Arial", 14),
    text_color=TEXT_COLOR,
    justify="center"
)
blink_features.pack(pady=8)


blink_start_button = ctk.CTkButton(
    blink_card,
    text="START BLINK MODE",
    height=40,
    width=220,
    corner_radius=10,
    font=("Arial", 14, "bold"),
    fg_color=ACCENT_COLOR,
    hover_color="#2563EB",
    command=lambda: start_mode("blink")
)
blink_start_button.pack(pady=(15, 7))


blink_stop_button = ctk.CTkButton(
    blink_card,
    text="STOP BLINK MODE",
    height=36,
    width=220,
    corner_radius=10,
    font=("Arial", 13, "bold"),
    fg_color=RED_COLOR,
    hover_color="#B91C1C",
    state="disabled",
    command=lambda: stop_mode("blink")
)
blink_stop_button.pack(pady=5)


# ==================================================
# STATUS UPDATE
# ==================================================

def set_status(text, color=GREEN_COLOR):

    status_dot.configure(text_color=color)
    message.configure(text=text)


# ==================================================
# BUTTON CONTROL
# ==================================================

def update_buttons():

    if active_mode is None:

        hand_start_button.configure(state="normal")
        blink_start_button.configure(state="normal")

        hand_stop_button.configure(state="disabled")
        blink_stop_button.configure(state="disabled")

    elif active_mode == "hand":

        hand_start_button.configure(state="disabled")
        blink_start_button.configure(state="disabled")

        hand_stop_button.configure(state="normal")
        blink_stop_button.configure(state="disabled")

    elif active_mode == "blink":

        hand_start_button.configure(state="disabled")
        blink_start_button.configure(state="disabled")

        hand_stop_button.configure(state="disabled")
        blink_stop_button.configure(state="normal")


# ==================================================
# START MODE
# ==================================================

def start_mode(mode):

    global active_mode, active_stop_event

    if active_mode is not None or closing:
        return

    active_mode = mode
    active_stop_event = threading.Event()

    update_buttons()

    if mode == "hand":

        set_status(
            "HAND MODE ACTIVE | Webcam is running",
            GREEN_COLOR
        )

        detection_function = run_hand_mode

    else:

        set_status(
            "BLINK MODE ACTIVE | Webcam is running",
            GREEN_COLOR
        )

        detection_function = run_blink_mode

    stop_event = active_stop_event

    worker = threading.Thread(
        target=run_detection,
        args=(mode, detection_function, stop_event),
        daemon=True
    )

    worker.start()


# ==================================================
# DETECTION THREAD
# ==================================================

def run_detection(mode, detection_function, stop_event):

    try:

        detection_function(stop_event)

    except Exception as error:

        print(f"{mode.capitalize()} Mode Error:", error)

    finally:

        if not closing:

            try:
                app.after(0, finish_mode, mode)
            except Exception:
                pass


# ==================================================
# STOP MODE
# ==================================================

def stop_mode(mode):

    if active_mode == mode and active_stop_event is not None:

        set_status(
            f"STOPPING {mode.upper()} MODE...",
            "#F59E0B"
        )

        active_stop_event.set()


# ==================================================
# FINISH MODE
# ==================================================

def finish_mode(mode):

    global active_mode, active_stop_event

    if closing or active_mode != mode:
        return

    active_mode = None
    active_stop_event = None

    update_buttons()

    set_status(
        "SYSTEM READY | Select a mode to get started",
        GREEN_COLOR
    )


# ==================================================
# EXIT APPLICATION
# ==================================================

def close_application():

    global closing

    closing = True

    if active_stop_event is not None:
        active_stop_event.set()

    app.destroy()


# EXIT BUTTON - ALWAYS AT BOTTOM

exit_button = ctk.CTkButton(
    app,
    text="✕   EXIT APPLICATION",
    width=230,
    height=45,
    corner_radius=10,
    font=("Arial", 14, "bold"),
    fg_color="#374151",
    hover_color="#991B1B",
    command=close_application
)

exit_button.pack(
    side="bottom",
    pady=(5, 15)
)


# ==================================================
# FOOTER
# ==================================================

footer = ctk.CTkLabel(
    app,
    text="PYTHON  •  MEDIAPIPE  •  OPENCV",
    font=("Arial", 10),
    text_color="#64748B"
)

footer.pack(side="bottom", pady=(0, 5))


# ==================================================
# WINDOW CLOSE
# ==================================================

app.protocol(
    "WM_DELETE_WINDOW",
    close_application
)


# ==================================================
# RUN APPLICATION
# ==================================================

app.mainloop()
