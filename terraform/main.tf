terraform {
  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "~> 5.0"
    }
  }
}

provider "google" {
  project = var.project_id
  region  = var.region
  zone    = var.zone
}

# --- NETWORKING ---

resource "google_compute_network" "k8s_vpc" {
  name                    = "k8s-vpc"
  auto_create_subnetworks = false
}

resource "google_compute_subnetwork" "k8s_subnet" {
  name          = "k8s-subnet"
  ip_cidr_range = "10.0.0.0/24"
  region        = var.region
  network       = google_compute_network.k8s_vpc.id
}

resource "google_compute_router" "k8s_router" {
  name    = "k8s-router"
  region  = var.region
  network = google_compute_network.k8s_vpc.id
}

resource "google_compute_router_nat" "k8s_nat" {
  name                               = "k8s-nat"
  router                             = google_compute_router.k8s_router.name
  region                             = var.region
  nat_ip_allocate_option             = "AUTO_ONLY"
  source_subnetwork_ip_ranges_to_nat = "ALL_SUBNETWORKS_ALL_IP_RANGES"
}

# --- FIREWALL RULES ---

resource "google_compute_firewall" "allow_internal" {
  name    = "allow-internal"
  network = google_compute_network.k8s_vpc.name

  allow {
    protocol = "tcp"
    ports    = ["0-65535"]
  }
  allow {
    protocol = "udp"
    ports    = ["0-65535"]
  }
  allow {
    protocol = "icmp"
  }

  source_ranges = ["10.0.0.0/24"]
}

resource "google_compute_firewall" "allow_external" {
  name    = "allow-external"
  network = google_compute_network.k8s_vpc.name

  allow {
    protocol = "tcp"
    ports    = ["22", "6443", "8000", "30000-32767"]
  }

  source_ranges = ["0.0.0.0/0"]
}

resource "google_compute_firewall" "allow_nodeport" {
  name    = "allow-nodeport"
  network = google_compute_network.k8s_vpc.name

  allow {
    protocol = "tcp"
    ports    = ["30080"]
  }

  source_ranges = ["0.0.0.0/0"]
}

# --- MASTER NODE ---

resource "google_compute_instance" "master" {
  name         = "k8s-master"
  machine_type = var.machine_type
  zone         = var.zone

  tags = ["k8s-master"]

  boot_disk {
    initialize_params {
      image = data.google_compute_image.ubuntu.self_link
      size  = 50
    }
  }

  network_interface {
    subnetwork = google_compute_subnetwork.k8s_subnet.id
    access_config {}
  }

  metadata = {
    ssh-keys = "ubuntu:${file("I:/Gcloud/keys.pub")}"
  }
}

# --- WORKER NODES ---

resource "google_compute_instance" "workers" {
  count        = var.node_count
  name         = "k8s-worker-${count.index + 1}"
  machine_type = var.machine_type
  zone         = var.zone

  tags = ["k8s-worker"]

  boot_disk {
    initialize_params {
      image = data.google_compute_image.ubuntu.self_link
      size  = 50
    }
  }

  network_interface {
    subnetwork = google_compute_subnetwork.k8s_subnet.id
    access_config {}
  }

  metadata = {
    ssh-keys = "ubuntu:${file("I:/Gcloud/keys.pub")}"
  }
}