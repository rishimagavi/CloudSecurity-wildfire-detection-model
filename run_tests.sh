#!/bin/bash
# Run all load tests sequentially
# Run from ~/wildfire-detection-backend-cloud-app on master VM



source ~/locust-env/bin/activate
export PATH=$PATH:~/locust-env/bin

HOST="http://10.0.0.4:30080"
LOCUST_FILE="locustfile.py"

echo "=== TEST 1: 1 Pod ==="
kubectl scale deployment wildfire-api --replicas=1
kubectl rollout status deployment/wildfire-api
sleep 30
locust -f $LOCUST_FILE --host=$HOST --headless -u 10 -r 1 --run-time 90s --csv=results_1pod
echo "1 pod test complete"

echo "=== TEST 2: 2 Pods ==="
kubectl scale deployment wildfire-api --replicas=2
kubectl rollout status deployment/wildfire-api
sleep 30
locust -f $LOCUST_FILE --host=$HOST --headless -u 20 -r 1 --run-time 90s --csv=results_2pod
echo "2 pod test complete"

echo "=== TEST 3: 4 Pods ==="
kubectl scale deployment wildfire-api --replicas=4
kubectl rollout status deployment/wildfire-api
sleep 30
locust -f $LOCUST_FILE --host=$HOST --headless -u 40 -r 1 --run-time 90s --csv=results_4pod
echo "4 pod test complete"

echo "=== TEST 4: 8 Pods ==="
kubectl scale deployment wildfire-api --replicas=8
kubectl rollout status deployment/wildfire-api
sleep 30
locust -f $LOCUST_FILE --host=$HOST --headless -u 80 -r 1 --run-time 90s --csv=results_8pod
echo "8 pod test complete"

echo "=== ALL TESTS COMPLETE ==="
echo "Results saved to results_optimised_*pod_stats.csv"