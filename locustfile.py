import base64
import os
import random
from locust import HttpUser, task, between

# Load and encode all test images once at startup
IMAGE_DIR = "demo-images"
ENCODED_IMAGES = []

for filename in os.listdir(IMAGE_DIR):
    if filename.lower().endswith((".jpg", ".jpeg", ".png")):
        with open(os.path.join(IMAGE_DIR, filename), "rb") as f:
            encoded = base64.b64encode(f.read()).decode("utf-8")
            ENCODED_IMAGES.append(encoded)

print(f"Loaded {len(ENCODED_IMAGES)} test images")


class WildfireAPIUser(HttpUser):
    # Each simulated user waits 1-3 seconds between tasks
    # This simulates realistic user behaviour
    wait_time = between(0.1, 0.5)

    @task(3)
    def predict(self):
        """
        Weighted task - runs 3x more than annotate
        Simulates a user sending an image for detection
        """
        payload = {
            "uuid": f"test-{random.randint(1000, 9999)}",
            "image": random.choice(ENCODED_IMAGES)
        }

        with self.client.post(
            "/api/predict",
            json=payload,
            catch_response=True
        ) as response:
            if response.status_code == 200:
                data = response.json()
                # Validate response has required fields
                if "count" in data and "boxes" in data:
                    response.success()
                else:
                    response.failure("Missing required fields in response")
            else:
                response.failure(f"HTTP {response.status_code}")

    @task(1)
    def annotate(self):
        """
        Runs 1x - simulates a user requesting annotated image
        """
        payload = {
            "uuid": f"test-{random.randint(1000, 9999)}",
            "image": random.choice(ENCODED_IMAGES)
        }

        with self.client.post(
            "/api/annotate",
            json=payload,
            catch_response=True
        ) as response:
            if response.status_code == 200:
                data = response.json()
                if "image" in data:
                    response.success()
                else:
                    response.failure("Missing image in response")
            else:
                response.failure(f"HTTP {response.status_code}")