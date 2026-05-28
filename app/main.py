from fastapi import FastAPI, HTTPException
from app.schemas import PredictRequest
from app.utils import decode_base64_image, encode_image_to_base64
from app.model import run_inference
import asyncio
from functools import partial

app = FastAPI()

@app.get("/")
def root():
    return {"message": "Wildfire Detection API Running"}

@app.post("/api/predict")
async def predict(request: PredictRequest):
    try:
        image = decode_base64_image(request.image)
        if image is None:
            raise HTTPException(status_code=400, detail="Invalid image data")
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Bad request: {str(e)}")

    # Run CPU-bound inference in a thread pool
    # This prevents blocking the async event loop
    loop = asyncio.get_event_loop()
    results = await loop.run_in_executor(None, partial(run_inference, image))
    result = results[0]

    detections = []
    boxes = []

    for box in result.boxes:
        cls = int(box.cls[0])
        label = result.names[cls]
        conf = float(box.conf[0])
        x1, y1, x2, y2 = box.xyxy[0]

        detections.append(label)
        boxes.append({
            "x": float(x1),
            "y": float(y1),
            "width": float(x2 - x1),
            "height": float(y2 - y1),
            "probability": conf
        })

    return {
        "uuid": request.uuid,
        "count": len(detections),
        "detections": detections,
        "boxes": boxes,
        "speed_preprocess_ms": result.speed["preprocess"],
        "speed_inference_ms": result.speed["inference"],
        "speed_postprocess_ms": result.speed["postprocess"]
    }

@app.post("/api/annotate")
async def annotate(request: PredictRequest):
    try:
        image = decode_base64_image(request.image)
        if image is None:
            raise HTTPException(status_code=400, detail="Invalid image data")
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Bad request: {str(e)}")

    loop = asyncio.get_event_loop()
    results = await loop.run_in_executor(None, partial(run_inference, image))
    annotated_image = results[0].plot()

    encoded_image = encode_image_to_base64(annotated_image)

    return {
        "uuid": request.uuid,
        "image": encoded_image
    }