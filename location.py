import win32api
import win32con
import cv2
import numpy as np
import math
import time
import pyautogui
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision

MODEL_PATH = 'hand_landmarker.task'
MOUSESMOOTHING = 0.2
SMOOTHING = 0.5
FRAME_REDUCTION = 0.3
prev_x, prev_y = 0, 0
smoothed_dist = 0
last_click_time = 0
DOUBLE_CLICK_TIMEOUT = 1
is_holding = False

base_options = python.BaseOptions(model_asset_path=MODEL_PATH)
options = vision.HandLandmarkerOptions(
    running_mode=vision.RunningMode.VIDEO,
    base_options=base_options,
    num_hands=2
)
detector = vision.HandLandmarker.create_from_options(options)

handmarks = [(0,1),(1,2),(2,3),(3,4),(0,5),(5,6),(6,7),(7,8),(0,9),(9,10),(10,11),(11,12),(0,13),(13,14),(14,15),(15,16),(0,17),(17,18),(18,19),(19,20)]
caps = cv2.VideoCapture(0)
check = 0

def tracking(pos, screen, check):
    global prev_x, prev_y

    target_x = np.interp(pos[0], [FRAME_REDUCTION, 1 - FRAME_REDUCTION], [0, screen[1]])
    target_y = np.interp(pos[1], [FRAME_REDUCTION, 1 - FRAME_REDUCTION], [0, screen[0]])
    
    if np.isnan(target_x) or np.isnan(target_y):
        return check
        
    target_x = np.clip(target_x, 0, screen[1])
    target_y = np.clip(target_y, 0, screen[0])
    
    curr_x = prev_x + (target_x - prev_x) * MOUSESMOOTHING
    curr_y = prev_y + (target_y - prev_y) * MOUSESMOOTHING
    
    if not np.isnan(curr_x) and not np.isnan(curr_y):
        try:
            win32api.SetCursorPos((int(curr_x), int(curr_y)))
            prev_x, prev_y = curr_x, curr_y
        except:
            pass
    return check

while True:
    data, image = caps.read()
    if not data: break
    image = cv2.flip(image, 1)
    ogimage = image.copy()
    h, w, _ = ogimage.shape
    
    image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=image_rgb)
    results = detector.detect_for_video(mp_image, int(time.time() * 1000))

    if results.hand_landmarks:
        screen_width, screen_height = pyautogui.size()
        
        for count, landmarks in enumerate(results.hand_landmarks):
            if len(landmarks) < 21: continue
            
            for landmark in landmarks:
                cx, cy = int(landmark.x * w), int(landmark.y * h)
                cv2.circle(ogimage, (cx, cy), 2, (0, 255, 0), cv2.FILLED)
            
            if(check or is_holding):
                chckcolour = (0,0,255)
            else:
                chckcolour = (255,0,0)
                
            cv2.line(ogimage, (int(landmarks[4].x* w),int(landmarks[4].y* h)),(int(landmarks[8].x* w),int(landmarks[8].y* h)), chckcolour, 1)
            
            xc = (landmarks[0].x + landmarks[1].x + landmarks[2].x + landmarks[5].x + landmarks[9].x + landmarks[13].x + landmarks[17].x) / 7
            yc = (landmarks[0].y + landmarks[1].y + landmarks[2].y + landmarks[5].y + landmarks[9].y + landmarks[13].y + landmarks[17].y) / 7
            
            check = tracking([xc, yc], [screen_height, screen_width], check)
            
            pos = int(landmarks[8].x * w), int(landmarks[8].y * h)
            dist = math.sqrt((landmarks[8].x - landmarks[4].x)**2 + (landmarks[8].y - landmarks[4].y)**2)
            
            if smoothed_dist is None:
                smoothed_dist = dist
            else:
                smoothed_dist = (1 - SMOOTHING) * smoothed_dist + SMOOTHING * dist
            
            cv2.putText(ogimage,str(int(smoothed_dist*100)),pos, cv2.FONT_HERSHEY_SIMPLEX, 1, chckcolour, 1)
            
            d_index = math.sqrt((landmarks[8].x - xc)**2 + (landmarks[8].y - yc)**2)
            d_middle = math.sqrt((landmarks[12].x - xc)**2 + (landmarks[12].y - yc)**2)
            d_ring = math.sqrt((landmarks[16].x - xc)**2 + (landmarks[16].y - yc)**2)
            d_pinky = math.sqrt((landmarks[20].x - xc)**2 + (landmarks[20].y - yc)**2)
            
            is_fist = d_index < 0.18 and d_middle < 0.18 and d_ring < 0.18 and d_pinky < 0.18
            pos2 = int(landmarks[8].x * w), int(landmarks[8].y * (h-200)) if h > 200 else int(landmarks[8].y * h)
            if is_fist:
                cv2.putText(ogimage,str("Holding"),pos2, cv2.FONT_HERSHEY_SIMPLEX, 1, chckcolour, 2)
                if not is_holding:
                    win32api.mouse_event(win32con.MOUSEEVENTF_LEFTDOWN, 0, 0)
                    is_holding = True
            else:
                if is_holding:
                    win32api.mouse_event(win32con.MOUSEEVENTF_LEFTUP, 0, 0)
                    is_holding = False
                
                if smoothed_dist <= 0.04 and check == 0:
                    check = 1
                    current_time = time.time()
                    if current_time - last_click_time < DOUBLE_CLICK_TIMEOUT:
                        win32api.mouse_event(win32con.MOUSEEVENTF_LEFTDOWN, 0, 0)
                        win32api.mouse_event(win32con.MOUSEEVENTF_LEFTUP, 0, 0)
                        win32api.mouse_event(win32con.MOUSEEVENTF_LEFTDOWN, 0, 0)
                        win32api.mouse_event(win32con.MOUSEEVENTF_LEFTUP, 0, 0)
                        last_click_time = 0
                    else:
                        win32api.mouse_event(win32con.MOUSEEVENTF_LEFTDOWN, 0, 0)
                        win32api.mouse_event(win32con.MOUSEEVENTF_LEFTUP, 0, 0)
                        last_click_time = current_time
                elif smoothed_dist > 0.04:
                    check = 0

    cv2.rectangle(ogimage, (int(w*FRAME_REDUCTION), int(h*FRAME_REDUCTION)), 
                  (int(w*(1-FRAME_REDUCTION)), int(h*(1-FRAME_REDUCTION))), (255,0,0), 1)
    cv2.imshow('Handtracker', ogimage)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

detector.close()
caps.release()
cv2.destroyAllWindows()