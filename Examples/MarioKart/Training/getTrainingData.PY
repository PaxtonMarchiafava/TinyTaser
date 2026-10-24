
import cv2
import os
from pathlib import Path
import random

getTestImage = 0
jitter_ratio = 0.1  # Maximum jitter: ±10%


# Crop region (pixels)
x = 200
y = 1000
width = 76
height = 55

script_dir = Path(__file__).resolve().parent
video_path = script_dir / "vids" / "firstHalf.mp4"
output_folder = script_dir / "img"
txt_path = script_dir / "labels.txt"

os.makedirs(output_folder, exist_ok=True)

cap = cv2.VideoCapture(str(video_path))
frame_number = 0

if getTestImage:
  while True:
    frame_number += 1

    success, frame = cap.read()
    if not success:
      break

    if frame_number % 100 == 0:

      filename = f"testFrame_{frame_number:07d}.png"
      output_path = output_folder / filename

      cv2.imwrite(str(output_path), frame)

    if frame_number % 1000 == 0:
      print(f"Frame {frame_number} completed")
else:
  with open(txt_path, "a", encoding="utf-8") as txt_file:
    while True:
      success, frame = cap.read()
      if not success:
        break

      jitter_x = random.randint(-int(width * jitter_ratio), int(width * jitter_ratio))
      jitter_y = random.randint(-int(height * jitter_ratio), int(height * jitter_ratio))
      crop_x = x + jitter_x
      crop_y = y + jitter_y
      cropped_frame = frame[crop_y:crop_y + height, crop_x:crop_x + width]

      filename = f"firstHalf_frame_{frame_number:07d}.png"
      output_path = output_folder / filename

      cv2.imwrite(str(output_path), cropped_frame)

      # Write filename, tab, and placeholder 0
      txt_file.write(f"{filename}\t0\n")

      frame_number += 1

      if frame_number % 1000 == 0:
        print(f"Frame {frame_number} completed")

  cap.release()

  print(f"Extracted {frame_number} cropped frames to '{output_folder}'")
  print(f"Labels saved to '{txt_path}'")
