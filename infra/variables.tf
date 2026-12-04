variable "app_port" {
  description = "Port on this machine where the app is published (Nginx gateway)."
  type        = number
  default     = 8080
}

variable "db_password" {
  description = "Password for the PostgreSQL database. Use the same password as in the project's .env file. It is never written into the code."
  type        = string
  sensitive   = true
}

variable "quotes_api_image" {
  description = "Image name and tag built from the quotes-api folder."
  type        = string
  default     = "infraguard-quotes-api:latest"
}

variable "web_image" {
  description = "Image name and tag built from the web folder."
  type        = string
  default     = "infraguard-web:latest"
}
