output "app_url" {
  description = "Open this address in the browser after apply to use the app."
  value       = "http://localhost:${var.app_port}"
}
