# Touchless Scrolling System

A computer vision-based application that allows users to scroll through content without touching a mouse or keyboard. The system uses hand gestures and eye blinks to provide a touchless scrolling experience through a simple graphical user interface.

## Application Screenshot

![Touchless Scrolling System GUI](screenshot/gui.png)

## Features

### 1. Hand Gesture Mode
- Uses real-time hand tracking through a webcam.
- Pinch gesture to resume scrolling.
- Open palm gesture to pause scrolling.
- Hand movement to control scrolling direction.

### 2. Eye Blink Mode
- Uses facial landmark detection to track eye movements.
- Single blink to scroll down.
- Double blink to scroll up.
- Enables hands-free scrolling.

### 3. Graphical User Interface
- Simple and user-friendly dashboard.
- Separate controls for Hand Gesture Mode and Eye Blink Mode.
- Start and Stop functionality.
- Displays the current application status.

## Technologies Used

- Python
- OpenCV
- MediaPipe
- PyAutoGUI
- CustomTkinter

## Project Structure

```text
touchless_scrolling/
│
├── models/
│   ├── hand_landmarker.task
│   └── face_landmarker.task
│
├── screenshots/
│   └── gui_home.png
│
├── hand_detection.py
├── blink_detection.py
├── gui.py
├── main.py
├── requirements.txt
├── README.md
└── .gitignore
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/Kadhija-03/touchless-scrolling-system.git
```

### 2. Navigate to the Project Directory

```bash
cd touchless-scrolling-system
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

### 4. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### 5. Run the Application

```bash
python main.py
```

Allow webcam access when prompted.

## How to Use

1. Launch the application.
2. Choose either Hand Gesture Mode or Eye Blink Mode.
3. Click the Start button.
4. Perform the corresponding gestures to control scrolling.
5. Click Stop to end the selected mode.
6. Use Exit Application to close the program.

**Note:** Only one detection mode can access the webcam at a time.

## Project Objective

The objective of this project is to develop a touchless human-computer interaction system that enables users to control screen scrolling through natural hand gestures and eye blinks. It explores the use of computer vision for accessible and hands-free interaction.

## Author

**Kadhija S**


GitHub: [Kadhija-03](https://github.com/Kadhija-03)
