variable "project_id" {
  description = "Your GCP project ID"
  type        = string
  default     = "cloud-assignment-1-493610"
}

variable "region" {
  description = "GCP region to deploy resources"
  type        = string
  default     = "australia-southeast1"
}

variable "zone" {
  description = "GCP zone to deploy VMs"
  type        = string
  default     = "australia-southeast1-a"
}

variable "machine_type" {
  description = "VM size - exactly 4 vCPU and 8GB RAM as per assignment spec"
  type        = string
  default     = "e2-custom-4-8192"
}

variable "node_count" {
  description = "Number of worker nodes"
  type        = number
  default     = 2
}