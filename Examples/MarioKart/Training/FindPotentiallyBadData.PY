from pathlib import Path
import pandas as pd
import numpy as np
import tensorflow as tf
from PIL import Image
import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk

# Paths
script_dir = Path(__file__).resolve().parent

model_path = script_dir / "marioKart_model.keras"
image_folder = script_dir / "img"
csv_path = script_dir / "labels.txt"

# Image dimensions (width, height)
image_size = (60, 45)

# Class labels
class_labels = [
    "0", "1", "2", "3", "4", "5",
    "6", "7", "8", "9", "10", "N/A"
]

# Load model
model = tf.keras.models.load_model(model_path)

# Load CSV (tab-separated, no header)
df = pd.read_csv(
    csv_path,
    sep="\t",
    header=None,
    names=["filename", "expected"]
)

# Convert expected labels to strings
df["expected"] = df["expected"].astype(str)

# Load images and prepare batch
images = []

for filename in df["filename"]:
    image_path = image_folder / filename

    with Image.open(image_path) as img:
        img = img.convert("RGB")
        img = img.resize(image_size)

        images.append(np.array(img))

# Convert to NumPy array
images = np.array(images, dtype=np.float32)

# Normalize if your model was trained with normalized images
images /= 255.0

# Get raw model outputs (logits)
logits = model.predict(images, batch_size=256, verbose=1)

# Convert logits to probabilities using softmax
predictions = tf.nn.softmax(logits, axis=1).numpy()

# Get predicted class and maximum confidence
predicted_classes = np.argmax(predictions, axis=1)
confidence = np.max(predictions, axis=1)

# Add results to dataframe
df["predicted"] = predicted_classes.astype(str)
df["confidence"] = confidence

# Sort by lowest confidence
lowest_confidence = df.sort_values(
    by="confidence",
    ascending=True
).head(50)

# Print results
print("\n50 Lowest Confidence Predictions:\n")

for index, row in lowest_confidence.iterrows():

    # Get all class probabilities for this image
    class_confidences = predictions[index]

    print(
        f"\nFile: {row['filename']} | "
        f"Expected: {row['expected']} | "
        f"Predicted: {row['predicted']} | "
        f"Confidence: {row['confidence']:.4f}"
    )

    for class_index, class_confidence in enumerate(class_confidences):
        print(
            f"    Class {class_index}: "
            f"{class_confidence:.4%}"
        )



# Create Tkinter window
root = tk.Tk()
root.title("Mario Kart Model Evaluator")
root.geometry("1000x750")
root.configure(bg="#1e1e1e")

# Dark theme colors
BG = "#1e1e1e"
PANEL = "#252526"
FG = "#ffffff"
ACCENT = "#007acc"
GREEN = "#4ec9b0"
RED = "#f44747"

# Current image index
current_index = 0

# Store image reference
photo = None

# Image display
image_label = tk.Label(
    root,
    bg=BG
)

image_label.pack(pady=10)

# Information display
info_label = tk.Label(
    root,
    text="",
    font=("Consolas", 12),
    bg=PANEL,
    fg=FG,
    justify="left",
    anchor="w",
    padx=15,
    pady=10
)

info_label.pack(fill="x", padx=20, pady=10)

# Confidence display
confidence_label = tk.Label(
    root,
    text="",
    font=("Consolas", 11),
    bg=BG,
    fg=FG,
    justify="left",
    anchor="w"
)

confidence_label.pack(fill="both", expand=True, padx=20, pady=10)

# Navigation display
navigation_label = tk.Label(
    root,
    text="Press ENTER to view the next image",
    font=("Arial", 12),
    bg=BG,
    fg="#aaaaaa"
)

navigation_label.pack(pady=10)


def show_image(index):

    global photo

    # Get current row
    row = lowest_confidence.iloc[index]

    filename = row["filename"]
    expected = str(float(row["expected"]))
    predicted = str(float(row["predicted"]))
    confidence = row["confidence"]

    # Get image
    image_path = image_folder / filename

    img = Image.open(image_path).convert("RGB")

    # Resize for display
    img.thumbnail((600, 350))

    photo = ImageTk.PhotoImage(img)

    image_label.configure(image=photo)

    # Determine correctness
    correct = expected == predicted

    result_text = "CORRECT" if correct else "INCORRECT"
    result_color = GREEN if correct else RED

    # Display information
    info_label.configure(
        text=(
            f"Image: {index + 1} / {len(lowest_confidence)}\n"
            f"Filename: {filename}\n"
            f"Expected: {expected}\n"
            f"Predicted: {predicted}\n"
            f"Confidence: {confidence:.4%}\n"
            f"Result: {result_text}"
        ),
        fg=result_color
    )

    # Get confidence values for this image
    original_index = lowest_confidence.index[index]

    class_confidences = predictions[original_index]

    # Format all class confidences
    confidence_text = ""

    for class_index, class_confidence in enumerate(class_confidences):

        label = class_labels[class_index]

        confidence_text += (
            f"Class {label:>3}: "
            f"{class_confidence:.4%}\n"
        )

    confidence_label.configure(
        text=confidence_text,
        fg=FG
    )

    root.title(
        f"Mario Kart Model Evaluator - "
        f"{index + 1}/{len(lowest_confidence)}"
    )


def next_image(event=None):

    global current_index

    if current_index < len(lowest_confidence) - 1:

        current_index += 1

        show_image(current_index)


# Advance only when Enter is released
root.bind(
    "<KeyRelease-Return>",
    next_image
)

# Show first image
show_image(current_index)

# Start UI
root.mainloop()