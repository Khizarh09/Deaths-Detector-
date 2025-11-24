import cv2
import os

# Folder with all videos
input_folder = r"D:\Works\Ai-Vod-Review-Modularity-Work\Deaths-Detector-"

# Loop through all video files in the folder
for filename in os.listdir(input_folder):
    if filename.endswith(".mp4"):
        video_path = os.path.join(input_folder, filename)
        video_name = os.path.splitext(filename)[0]

        # Create output folder for this specific video
        output_dir = r"D:\Works\Ai-Vod-Review-Modularity-Work\Deaths-Detector-\frames"
        os.makedirs(output_dir, exist_ok=True)

        print(f"📹 Processing: {filename}")
        try:
            cap = cv2.VideoCapture(video_path)
            if not cap.isOpened():
                print(f"❌ Could not open video: {filename}")
                continue

            fps = cap.get(cv2.CAP_PROP_FPS)
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

            # We want 2 frames per second → interval = fps / 2
            frame_interval = max(int(fps), 1)
            frame_num = 0
            saved = 0

            while frame_num < total_frames:
                cap.set(cv2.CAP_PROP_POS_FRAMES, frame_num)
                ret, frame = cap.read()
                if not ret:
                    print(f"⚠️ Failed to read frame {frame_num} from {filename}")
                    break

                frame_filename = os.path.join(output_dir, f'{video_name}_frame_{frame_num}.jpg')
                cv2.imwrite(frame_filename, frame)
                saved += 1

                frame_num += frame_interval  # Move to next frame position

            cap.release()
            print(f"✅ Extracted {saved} frames from {filename} at {fps:.2f} FPS (2 FPS saved)\n")

        except Exception as e:
            print(f"❌ Error processing {filename}: {str(e)}\n")
