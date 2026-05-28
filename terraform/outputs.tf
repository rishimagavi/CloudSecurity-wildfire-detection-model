output "master_public_ip" {
  description = "Public IP address of the Kubernetes master node"
  value       = google_compute_instance.master.network_interface[0].access_config[0].nat_ip
}

output "worker_public_ips" {
  description = "Public IP addresses of the Kubernetes worker nodes"
  value       = [for w in google_compute_instance.workers : w.network_interface[0].access_config[0].nat_ip]
}

output "master_private_ip" {
  description = "Private IP of master (needed for kubeadm join command)"
  value       = google_compute_instance.master.network_interface[0].network_ip
}