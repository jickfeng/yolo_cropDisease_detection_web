from ultralytics import YOLO
import sys

def get_classes(model_path):
    try:
        model = YOLO(model_path)
        print(f"Classes for {model_path}:")
        print(model.names)
    except Exception as e:
        print(f"Error loading model {model_path}: {e}")

if __name__ == "__main__":
    old_model = r"c:\Users\HP\Desktop\yolo_cropDisease_detection_web\yolo_cropDisease_detection_web\yolo_cropDisease_detection_flask\weights\rice_best.pt"
    new_model = r"c:\Users\HP\Desktop\yolo_cropDisease_detection_web\rice_best.pt"
    print("--- Old Model ---")
    get_classes(old_model)
    print("\n--- New Model ---")
    get_classes(new_model)
