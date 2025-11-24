import os
from moviepy.editor import VideoFileClip

# ===== CONFIG =====
VIDEO_PATH = r"D:\Works\Ai-Vod-Review-Modularity-Work\Deaths-Detector-\gameplay.mp4"
DEATH_EVENTS_FILE = r"D:\Works\Ai-Vod-Review-Modularity-Work\Deaths-Detector-\deaths.txt"
OUTPUT_FOLDER = r"D:\Works\Ai-Vod-Review-Modularity-Work\Deaths-Detector-\clips"
FPS = 60  # your video FPS

# ===== SETUP =====
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

# ===== LOAD DEATH FRAME NUMBERS =====
death_frames = []
with open(DEATH_EVENTS_FILE, "r") as f:
    for line in f:
        if line.strip():
            frame_name = line.split("|")[0].strip()
            name, _ = os.path.splitext(frame_name)   # remove extension
            try:
                frame_num = int(name.split("_")[-1])  # take number after last "_"
                death_frames.append(frame_num)
            except ValueError:
                print(f"⚠️ Skipped invalid frame name: {frame_name}")

# ===== EXTRACT CLIPS =====
clip = VideoFileClip(VIDEO_PATH)
video_duration = clip.duration

for i, death_frame in enumerate(death_frames, start=1):
    center_time = death_frame / FPS  # convert frame to seconds
    start = max(center_time - 10, 0)  # 10 seconds before
    end = min(center_time, video_duration)  # up to event time

    output_path = os.path.join(OUTPUT_FOLDER, f"death_clip_{i+130}.mp4")
    subclip = clip.subclip(start, end)
    subclip.write_videofile(output_path, codec="libx264", audio=False)
    print(f"🎬 Saved: {output_path}")
