#!/bin/bash
# Run this on BOTH workers after master setup completes
# Replace the join command below with the one printed by setup_master.sh

set -e

echo "=== Resetting any previous Kubernetes state ==="
sudo kubeadm reset -f 2>/dev/null || true
sudo rm -rf /etc/kubernetes $HOME/.kube 2>/dev/null || true

echo "=== Joining cluster ==="
# This gets updated automatically each session
sudo $(cat ~/join_command.txt)

echo "=== Worker joined successfully ==="