from flask import Flask, render_template, request, redirect, url_for
from werkzeug.utils import secure_filename
import os
import cv2
import numpy as np
import subprocess
import time
import pytesseract
import threading, webbrowser

# ==================== APP ====================
app = Flask(__name__)

# ==================== PATHS ====================
BASE_DIR = os.getcwd()
UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")
CLIP_FOLDER = os.path.join(BASE_DIR, "static", "clips")
FFMPEG_PATH = os.path.join(BASE_DIR, "ffmpeg", "ffmpeg.exe")

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(CLIP_FOLDER, exist_ok=True)

# ==================== CONFIG ====================
ALLOWED_EXTENSIONS = {"mp4", "mov", "mkv", "avi"}
SCAN_SKIP_SECONDS = 10        # scan interval
POST_DEATH_SKIP_SECONDS = 50  # hard skip after detection
PRE_CLIP_SECONDS = 20         # clip duration BEFORE detection

pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)

# ==================== HELPERS ====================
def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def get_resolution(video_path):
    cap = cv2.VideoCapture(video_path)
    w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    cap.release()
    return w, h


def has_combat_report(frame):
    """OCR scan for 'Combat Report' text."""
    h, w, _ = frame.shape

    y_start = int(h * 0.31)
    y_end   = int(h * 0.35)
    x_start = int(w * 0.85)
    x_end   = int(w * 0.935)

    for i in range(8):
        offset = int(h * 0.026 * i)
        y1 = y_start + offset
        y2 = y_end + offset

        crop = frame[y1:y2, x_start:x_end]
        gray = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)

        _, bw = cv2.threshold(
            gray, 128, 255, cv2.THRESH_BINARY | cv2.THRESH_OTSU
        )

        text = pytesseract.image_to_string(bw, config="--psm 6").strip()

        if "combat report" in text.lower():
            return True

    return False


# ==================== CORE LOGIC ====================
def extract_death_clips(video_path, output_folder):
    print(f"🎬 Starting OCR-based extraction for {video_path}")

    cap = cv2.VideoCapture(video_path)
    fps = cap.get(cv2.CAP_PROP_FPS)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    duration = total_frames / fps

    current_time = 0.0
    death_counter = 0

    while current_time < duration:
        frame_num = int(current_time * fps)
        cap.set(cv2.CAP_PROP_POS_FRAMES, frame_num)

        ret, frame = cap.read()
        if not ret:
            current_time += SCAN_SKIP_SECONDS
            continue

        print(f"🔎 Scanning at {current_time:.1f}s")

        if has_combat_report(frame):
            death_counter += 1
            print(f"💀 Combat Report found at {current_time:.1f}s")

            start_time = max(0, current_time - PRE_CLIP_SECONDS)
            end_time = current_time

            clip_path = os.path.join(
                output_folder, f"clip_{death_counter}.mp4"
            )

            cmd = [
                FFMPEG_PATH,
                "-y",
                "-ss", str(start_time),
                "-to", str(end_time),
                "-i", video_path,
                "-c", "copy",
                clip_path
            ]

            subprocess.run(
                cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
            )

            print(f"✅ Saved {clip_path}")
            print(f"⏩ Hard skipping {POST_DEATH_SKIP_SECONDS}s")

            # HARD SKIP AFTER DEATH
            current_time += POST_DEATH_SKIP_SECONDS
        else:
            # Normal scan skip
            current_time += SCAN_SKIP_SECONDS

    cap.release()
    print(f"🎉 Extraction complete. Total clips: {death_counter}")


# ==================== ROUTES ====================
@app.route("/", methods=["GET"])
def index():
    clips = sorted(os.listdir(CLIP_FOLDER))
    return render_template("website.html", clips=clips)


@app.route("/upload", methods=["POST"])
def upload():
    total_start = time.time()
    print("📤 Upload received")

    if "video" not in request.files:
        return "No video uploaded", 400

    file = request.files["video"]
    if file.filename == "":
        return "No selected file", 400

    if not allowed_file(file.filename):
        return "Invalid file type", 400

    filename = secure_filename(file.filename)
    video_path = os.path.join(UPLOAD_FOLDER, filename)
    file.save(video_path)
    print(f"💾 Video saved: {video_path}")

    # Clear old clips
    for f in os.listdir(CLIP_FOLDER):
        os.remove(os.path.join(CLIP_FOLDER, f))

    extract_death_clips(video_path, CLIP_FOLDER)

    print(f"⏳ Total time: {time.time() - total_start:.2f}s")
    return redirect(url_for("index"))


# ==================== RUN SERVER ====================
if __name__ == "__main__":
    threading.Timer(
        1, lambda: webbrowser.open_new("http://127.0.0.1:5000/")
    ).start()

    print("🚀 Flask server running...")
    app.run(debug=True, port=5000, use_reloader=False)
