
from datetime import datetime
from pathlib import Path
import tensorflow as tf
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Dense, Flatten, Input, Dropout
from tensorflow.keras.losses import SparseCategoricalCrossentropy
from tensorflow.keras.optimizers import Adam
from tensorflow.keras.layers import (
    Conv2D, MaxPooling2D, BatchNormalization,
    GlobalAveragePooling2D
)
from tensorflow.keras.callbacks import EarlyStopping, ReduceLROnPlateau
import pandas as pd
import numpy as np
from PIL import Image

dateTimeStart = datetime.now()

script_dir = Path(__file__).resolve().parent

video_path = script_dir / "vids" / "simglePlayer1.mp4"
output_folder = script_dir / "img"

# Map original labels to class indices
label_map = {
  "0": 0,
  "1": 1,
  "2": 2,
  "3": 3,
  "4": 4,
  "5": 5,
  "6": 6,
  "7": 7,
  "8": 8,
  "9": 9,
  "10": 10,
  "N/A": 11
}

# Map predicted class indices back to original labels
reverse_map = {
  0: "0",
  1: "1",
  2: "2",
  3: "3",
  4: "4",
  5: "5",
  6: "6",
  7: "7",
  8: "8",
  9: "9",
  10: "10",
  11: "N/A"
}


def load_dataset(image_folder, labels_path, image_size=(60, 45)):
    df = pd.read_csv(
        labels_path,
        sep="\t",
        header=None,
        names=["filename", "result"],
        dtype=str,
        keep_default_na=False
    )

    # Normalize labels and convert to class indices
    df["result"] = df["result"].str.strip().map(label_map)

    if df["result"].isna().any():
        invalid = df.loc[df["result"].isna(), "result"]
        raise ValueError("Invalid or missing labels found in labels.txt")

    data = []

    for _, row in df.iterrows():
        image_path = Path(image_folder) / row["filename"]

        image = Image.open(image_path).convert("RGB")
        image = image.resize(image_size)

        data.append((
            np.array(image),
            int(row["result"])
        ))

    # Shuffle images and labels together
    np.random.shuffle(data)

    images = np.array([item[0] for item in data], dtype=np.float32)
    labels = np.array([item[1] for item in data], dtype=np.int64)

    # Split: 2/3 training, 1/3 testing
    split = int(len(images) * 2 / 3)

    train_images = images[:split]
    train_labels = labels[:split]

    test_images = images[split:]
    test_labels = labels[split:]

    return train_images, train_labels, test_images, test_labels

train_images, train_labels, test_images, test_labels = load_dataset(
  script_dir / "img",
  script_dir / "labels.txt"
)

print("Dataset Loaded")

# Normalize pixel values to [0, 1]
train_images /= 255.0
test_images /= 255.0

# model = Sequential([
#   Input(shape=(45, 60, 3)),
#   Flatten(),
#   Dense(128, activation="relu"),
#   Dense(64, activation="relu"),
#   Dropout(0.2),
#   Dense(12)
# ])
model = Sequential([
  Input(shape=(45, 60, 3)),

  Conv2D(32, (3, 3), padding="same", activation="relu"),
  BatchNormalization(),
  MaxPooling2D((2, 2)),

  Conv2D(64, (3, 3), padding="same", activation="relu"),
  BatchNormalization(),
  MaxPooling2D((2, 2)),

  Conv2D(128, (3, 3), padding="same", activation="relu"),
  BatchNormalization(),
  MaxPooling2D((2, 2)),

  GlobalAveragePooling2D(),
  Dense(128, activation="relu"),
  Dropout(0.2),
  Dense(12)
])

print("Model Loaded")

loss_fn = SparseCategoricalCrossentropy(from_logits=True)
optimizer = Adam(learning_rate=0.001)

# model.compile(
#   optimizer=optimizer,
#   loss=loss_fn,
#   metrics=["accuracy"]
# )
model.compile(
  optimizer=Adam(learning_rate=0.001),
  loss=SparseCategoricalCrossentropy(from_logits=True),
  metrics=["accuracy"]
)

callbacks = [
  EarlyStopping(
    monitor="val_loss",
    patience=5,
    restore_best_weights=True
  ),
  ReduceLROnPlateau(
    monitor="val_loss",
    factor=0.5,
    patience=2,
    min_lr=0.00001
  )
]

print("Compilation done")

# history = model.fit(
#   train_images,
#   train_labels,
#   epochs=15,
#   validation_data=(test_images, test_labels)
# )
history = model.fit(
  train_images,
  train_labels,
  epochs=50,
  validation_data=(test_images, test_labels),
  callbacks=callbacks,
  batch_size=64
)

print("Model fit complete")

print("Evaluation:", model.evaluate(test_images, test_labels))

# Example: predict the class of one test image
predictions = model.predict(test_images)

for i in range(min(50, len(predictions))):
# for i in range(len(predictions)):
  predicted_class = int(np.argmax(predictions[i]))
  predicted_label = reverse_map[predicted_class]
  actual_label = reverse_map[int(test_labels[i])]

  print(f"Predicted: {predicted_label}, Actual: {actual_label}")

model.save(script_dir / "marioKart_model.keras")

print("finished in " + str(datetime.now() - dateTimeStart))
