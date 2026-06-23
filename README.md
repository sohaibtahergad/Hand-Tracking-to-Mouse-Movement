# AI Gesture Control Mouse

An AI-powered virtual mouse system built in Python using Google's **MediaPipe Hand Landmarker** and **OpenCV**. The application processes live webcam feeds to map real-time hand movements and gestures to windows desktop operations like mouse positioning, left-clicking, double-clicking, and click-and-drag interactions.

This project uses low-level Windows API endpoints to simulate smooth hardware pointer events based on custom geometric distance scoring between multi-finger landmarks.

---

## Features

* **Center-of-Mass Tracking:** Uses the average spatial position of 7 key hand joints (knuckles and wrist) instead of a single fingertip, minimizing jitter and providing reliable pointer tracking.
* **Proportional Linear Smoothing:** Implements a dynamic interpolation scaling buffer (`MOUSESMOOTHING = 0.2`) to remove high-frequency hand tremors during microscopic workspace operations.
* **Dead-Zone Bounding Box:** Creates a dedicated internal tracking frame (`FRAME_REDUCTION = 0.3`) to let users access full display corners without stretching their arms past webcam focal limits.
* **Gesture Map Logic:**
* **Pinch To Click:** Brings the thumb (Landmark 4) and index finger (Landmark 8) within a strict Euclidean distance threshold to execute instant physical left-clicks.
* **Double Click:** Fast repeated pinches trigger double-click hooks via system time tracking.
* **Fist To Drag (Hold):** Folding all structural tracking fingers into a tight fist drops and locks the mouse state down, allowing seamless text highlighting or window dragging.



---

## Core Technologies & Libraries

* **Language:** Python 3.x
* **Computer Vision Engine:** OpenCV (`cv2`)
* **Machine Learning Pipelines:** Google MediaPipe (Vision Tasks API)
* **OS Automation Layer:** `pyautogui`, `win32api`, `win32con` (PyWin32 extensions)

---

## Prerequisites & Installation

This desktop application is optimized for Windows operating systems due to its reliance on low-level Win32 system binaries for fast, low-overhead mouse emulation.

1. **Clone the repository:**
```bash
git clone https://github.com/YOUR_USERNAME/YOUR_REPOSITORY_NAME.git
cd YOUR_REPOSITORY_NAME

```


2. **Install project dependencies:**
```bash
pip install opencv-python mediapipe pyautogui pywin32

```


3. **Download the MediaPipe Pipeline Task Model:**
* Download the official **Hand Landmarker Bundle** (`hand_landmarker.task`) from Google's MediaPipe documentation.
* Place the downloaded file directly inside the root folder of this project directory.


4. **Run the tracking software:**
```bash
python main.py

```


*(Press the **'q'** key inside the OpenCV camera feedback window to safely close background camera hooks and exit execution).*

---

## Project Structure

```text
├── main.py               # Application engine containing hand tracking pipelines, gesture checks, and Win32 automation
├── hand_landmarker.task  # Pre-trained MediaPipe hand framework binary (User provided)
└── README.md             # Documentation

```
