import requests
import cv2
from app.utils import encode_image_to_base64

# Load image from demo-images
img = cv2.imread("demo-images/image19.jpeg")  # change filename

encoded = encode_image_to_base64(img)

response = requests.post(
    "http://127.0.0.1:8000/api/annotate",
    json={
        "uuid": "test-123",
        "image": encoded
    }
)

print(response.json())