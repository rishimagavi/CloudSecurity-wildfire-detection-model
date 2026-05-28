from ultralytics import YOLO

model = YOLO("fire-models/fire_m.pt")

def run_inference(image):
    results = model(image, verbose=False)
    return results