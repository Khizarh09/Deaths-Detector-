import cv2
import os
import numpy as np
import shutil
import pytesseract
import re

# ===== CONFIG =====
FRAME_FOLDER = r'D:\Works\Ai-Vod-Review-Modularity-Work\Deaths-Detector-\frames'
DEATH_FOLDER = 'deaths'
OUTPUT_FILE = r"D:\Works\Ai-Vod-Review-Modularity-Work\Deaths-Detector-\deaths.txt"
FPS = 30  # Real FPS of the video (not how often frames were extracted)

# Detection thresholds
MIN_FRAME_GAP = 30 * 2        # minimum 2 sec gap (60fps * 2) to avoid duplicates

# Path to Tesseract (update if needed)
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

# ===== SETUP =====
os.makedirs(DEATH_FOLDER, exist_ok=True)

# ===== HELPERS =====
def get_frame_number(frame_name):
    """Extracts the last number from filename like videoplayback_123.jpg"""
    match = re.search(r'(\d+)', frame_name)
    if match:
        return int(match.group(1))
    return 0

frame_list = sorted(
    [f for f in os.listdir(FRAME_FOLDER) if f.lower().endswith('.jpg')],
    key=get_frame_number
)

def get_timestamp(frame_num, fps=30):
    total_seconds = frame_num / fps
    minutes = int(total_seconds // 60)
    seconds = int(total_seconds % 60)
    return f"{minutes:02}:{seconds:02}"

def is_death_screen(frame):
    """Check only a small central box. Must be 100% black to count as death."""
    h, w = frame.shape[:2]
    
    # Smaller central box (20% width, 15% height)
    x1, x2 = int(w * 0.4), int(w * 0.6)
    y1, y2 = int(h * 0.425), int(h * 0.575)
    cropped = frame[y1:y2, x1:x2]

    gray = cv2.cvtColor(cropped, cv2.COLOR_BGR2GRAY)

    # Strict: ALL pixels must be black (value == 0) to count as death
    return np.all(gray == 0)

# ===== MAIN LOOP =====
death_data = []
last_death_frame = -999999

for frame_name in frame_list:
    frame_num = get_frame_number(frame_name)
    if frame_num - last_death_frame < MIN_FRAME_GAP:
        continue

    path = os.path.join(FRAME_FOLDER, frame_name)
    frame = cv2.imread(path)
    if frame is None:
        continue

    if is_death_screen(frame):
        timestamp = get_timestamp(frame_num, FPS)
        reason = f"Death detected at {timestamp}."
        death_data.append((frame_name, reason))
        shutil.copy(path, os.path.join(DEATH_FOLDER, frame_name))
        last_death_frame = frame_num
        print(f"❌ Death detected: {frame_name} — {reason}")
    else:
        print(f"✅ Normal: {frame_name}")

# ===== SAVE OUTPUT =====
with open(OUTPUT_FILE, "w") as f:
    for frame_name, reason in death_data:
        f.write(f"{frame_name} | {reason}\n")

print(f"\n✅ DONE! Detected {len(death_data)} deaths. Saved to '{DEATH_FOLDER}'.")
