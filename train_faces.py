import cv2
import numpy as np
import os
from PIL import Image
import pickle

# Define paths
dataset_path = "dataset"
trainer_file = "trainer.yml"
label_map_file = "label_map.pkl"

# Initialize the recognizer
recognizer = cv2.face.LBPHFaceRecognizer_create()
detector = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")

faces_data = []
labels = []
label_map = {}

print("⏳ Training model...")

for root, dirs, files in os.walk(dataset_path):
    for file in files:
        if file.endswith(".jpg") or file.endswith(".png"):
            path = os.path.join(root, file)
            label_str = os.path.basename(root)  # Folder name as label

            # Assign unique integer label if not already assigned
            if label_str not in label_map:
                label_map[label_str] = len(label_map) + 1
            label = label_map[label_str]

            image = Image.open(path).convert("L")  # Convert to grayscale
            image_np = np.array(image, "uint8")

            faces = detector.detectMultiScale(image_np)
            for (x, y, w, h) in faces:
                faces_data.append(image_np[y:y+h, x:x+w])
                labels.append(label)

print(f"📂 Faces Data Count: {len(faces_data)}")
print(f"📝 Labels Count: {len(labels)}")

if len(faces_data) == 0:
    print("❌ No faces found in dataset. Training aborted.")
else:
    recognizer.train(faces_data, np.array(labels))

    # Save trained model
    recognizer.save(trainer_file)

    # Save label mapping
    with open(label_map_file, "wb") as f:
        pickle.dump(label_map, f)

    print(f"✅ Training complete! Model saved as {trainer_file}")
    print(f"✅ Label mapping saved as {label_map_file}")
