variable "region" {
  type    = string
  default = "us-east-1"
}

variable "name" {
  type    = string
  default = "orders"
}

variable "vpc_id" {
  type = string
}

variable "vpc_cidr" {
  type = string
}

variable "admin_cidr" {
  type        = string
  description = "CIDR allowed to reach SSH, such as a VPN range."
}

variable "access_logs_bucket" {
  type = string
}
