#!/bin/bash
# ============================================
# Master Node Initialisation Script
# Run this ONLY on the master node AFTER
# setup_k8s.sh has completed on all nodes
# ============================================

set -e

echo "=== Resetting any previous Kubernetes state ==="
sudo kubeadm reset -f 2>/dev/null || true
sudo rm -rf /etc/kubernetes /var/lib/etcd $HOME/.kube 2>/dev/null || true

MASTER_PRIVATE_IP=$(hostname -I | awk '{print $1}')

echo "=== Initialising Kubernetes master ==="
sudo kubeadm init \
    --pod-network-cidr=192.168.0.0/16 \
    --apiserver-advertise-address=$MASTER_PRIVATE_IP

echo "=== Configuring kubectl ==="
mkdir -p $HOME/.kube
sudo cp -i /etc/kubernetes/admin.conf $HOME/.kube/config
sudo chown $(id -u):$(id -g) $HOME/.kube/config

echo "=== Installing Calico network plugin ==="
kubectl apply -f https://raw.githubusercontent.com/projectcalico/calico/v3.27.0/manifests/calico.yaml

echo "=== Authenticating Docker with Artifact Registry ==="
gcloud auth configure-docker australia-southeast1-docker.pkg.dev --quiet

echo "=== Deploying Wildfire API ==="
kubectl apply -f ~/k8s/deployment.yaml
kubectl apply -f ~/k8s/service.yaml

echo "=== Waiting for pod to be ready ==="
kubectl wait --for=condition=ready pod -l app=wildfire-api --timeout=120s

echo "=== Cluster is ready! ==="
kubectl get nodes
kubectl get pods
kubectl get services


echo "=== JOIN COMMAND FOR WORKERS ==="
kubeadm token create --print-join-command
echo "================================"