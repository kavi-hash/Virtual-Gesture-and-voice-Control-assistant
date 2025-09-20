import cv2
import mediapipe as mp
import pyautogui
import time

# ----------------------------
# Mediapipe Hand Detector
# ----------------------------
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(min_detection_confidence=0.7,
                       min_tracking_confidence=0.7)
mp_draw = mp.solutions.drawing_utils

# ----------------------------
# Keyboard Layout Optimized
# ----------------------------
keys = [
    ["1","2","3","4","5","6","7","8","9","0"],
    ["Q","W","E","R","T","Y","U","I","O","P"],
    ["A","S","D","F","G","H","J","K","L"],
    ["Z","X","C","V","B","N","M"],
    ["SPACE","BACK","ENTER","TAB","SHIFT","CAPS"]
]

# ----------------------------
# Draw Optimized 3D Keyboard
# ----------------------------
def draw_keyboard(img, pressed_key=None):
    overlay = img.copy()
    h, w, _ = img.shape

    # Key size
    key_w, key_h = 80, 70
    key_spacing_x, key_spacing_y = 15, 15
    start_x, start_y = 50, 50

    for row_index, row in enumerate(keys):
        # Shift row slightly for visual alignment like real keyboard
        row_offset = 0
        if row_index == 2:
            row_offset = key_w//2
        elif row_index == 3:
            row_offset = key_w

        for col_index, key in enumerate(row):
            x = start_x + col_index * (key_w + key_spacing_x) + row_offset
            y = start_y + row_index * (key_h + key_spacing_y)

            # 3D shadow effect
            shadow_offset = 5
            cv2.rectangle(overlay, (x + shadow_offset, y + shadow_offset),
                          (x + key_w + shadow_offset, y + key_h + shadow_offset),
                          (50,50,50), -1)

            # Key color
            if pressed_key == key:
                key_color = (0,180,0)  # green if pressed
            else:
                key_color = (200,200,200)

            # Draw key
            cv2.rectangle(overlay, (x, y), (x + key_w, y + key_h), key_color, -1)
            cv2.putText(overlay, key, (x + 15, y + 45),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0,0,0), 2)

    # Merge overlay with transparency
    alpha = 0.8
    cv2.addWeighted(overlay, alpha, img, 1-alpha, 0, img)
    return img

# ----------------------------
# Check Pressed Key
# ----------------------------
def check_key(x, y):
    key_w, key_h = 80, 70
    key_spacing_x, key_spacing_y = 15, 15
    start_x, start_y = 50, 50

    for row_index, row in enumerate(keys):
        row_offset = 0
        if row_index == 2:
            row_offset = key_w//2
        elif row_index == 3:
            row_offset = key_w

        for col_index, key in enumerate(row):
            x1 = start_x + col_index * (key_w + key_spacing_x) + row_offset
            y1 = start_y + row_index * (key_h + key_spacing_y)
            if x1 < x < x1 + key_w and y1 < y < y1 + key_h:
                return key
    return None

# ----------------------------
# Main Loop
# ----------------------------
cap = cv2.VideoCapture(0)
prev_key = None
cooldown = 0.3
last_time = time.time()
typed_sentence = ""
shift_on = False
caps_on = False

while True:
    ret, frame = cap.read()
    if not ret:
        break
    frame = cv2.flip(frame, 1)
    h, w, _ = frame.shape

    # Hand Detection
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    result = hands.process(rgb)
    pressed_key = None

    if result.multi_hand_landmarks:
        for hand_landmarks in result.multi_hand_landmarks:
            mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)
            x = int(hand_landmarks.landmark[8].x * w)
            y = int(hand_landmarks.landmark[8].y * h)
            cv2.circle(frame, (x, y), 10, (0,0,255), -1)

            pressed_key = check_key(x, y)

            # Handle key press
            if pressed_key and pressed_key != prev_key:
                if time.time() - last_time > cooldown:
                    if pressed_key == "SPACE":
                        typed_sentence += " "
                        pyautogui.press("space")
                    elif pressed_key == "BACK":
                        typed_sentence = typed_sentence[:-1]
                        pyautogui.press("backspace")
                    elif pressed_key == "ENTER":
                        typed_sentence += "\n"
                        pyautogui.press("enter")
                    elif pressed_key == "TAB":
                        typed_sentence += "\t"
                        pyautogui.press("tab")
                    elif pressed_key == "SHIFT":
                        shift_on = not shift_on
                    elif pressed_key == "CAPS":
                        caps_on = not caps_on
                    else:
                        char = pressed_key
                        if caps_on ^ shift_on:
                            char = char.upper()
                        else:
                            char = char.lower()
                        typed_sentence += char
                        pyautogui.press(char.lower())
                    prev_key = pressed_key
                    last_time = time.time()

    # Draw optimized keyboard
    frame = draw_keyboard(frame, pressed_key)

    # Live text display with semi-transparent background
    overlay = frame.copy()
    cv2.rectangle(overlay, (40, 500), (frame.shape[1]-40, 650), (0,0,0), -1)
    alpha = 0.5
    cv2.addWeighted(overlay, alpha, frame, 1 - alpha, 0, frame)

    y_offset = 540
    for line in typed_sentence.split("\n")[-3:]:
        cv2.putText(frame, line, (50, y_offset),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (255,255,255), 2)
        y_offset += 40

    cv2.imshow("Professional Virtual Keyboard", frame)
    if cv2.waitKey(1) & 0xFF == 27:  # ESC to exit
        break

cap.release()
cv2.destroyAllWindows()
