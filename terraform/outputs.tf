output "alb_dns_name" {
  description = "DNS name of the Application Load Balancer"
  value       = aws_lb.main.dns_name
}

output "alb_url" {
  description = "URL of the Application Load Balancer"
  value       = "http://${aws_lb.main.dns_name}"
}

output "ecr_auth_service_repository_uri" {
  description = "URI of the auth service ECR repository"
  value       = aws_ecr_repository.auth_service.repository_url
}

output "ecr_course_service_repository_uri" {
  description = "URI of the course service ECR repository"
  value       = aws_ecr_repository.course_service.repository_url
}

output "ecr_content_service_repository_uri" {
  description = "URI of the content service ECR repository"
  value       = aws_ecr_repository.content_service.repository_url
}

output "ecr_enrollment_service_repository_uri" {
  description = "URI of the enrollment service ECR repository"
  value       = aws_ecr_repository.enrollment_service.repository_url
}

output "ecr_quiz_service_repository_uri" {
  description = "URI of the quiz service ECR repository"
  value       = aws_ecr_repository.quiz_service.repository_url
}

output "ecr_frontend_repository_uri" {
  description = "URI of the frontend ECR repository"
  value       = aws_ecr_repository.frontend.repository_url
}

output "monitoring_instance_public_ip" {
  description = "Public IP address of the monitoring instance"
  value       = aws_instance.monitoring.public_ip
}

output "prometheus_url" {
  description = "URL to access Prometheus"
  value       = "http://${aws_instance.monitoring.public_ip}:9090"
}

output "grafana_url" {
  description = "URL to access Grafana"
  value       = "http://${aws_instance.monitoring.public_ip}:3000"
}

output "vpc_id" {
  description = "ID of the VPC"
  value       = aws_vpc.main.id
}

output "ecs_cluster_name" {
  description = "Name of the ECS cluster"
  value       = aws_ecs_cluster.main.name
}

output "nat_instance_public_ip" {
  description = "Public IP of the NAT instance"
  value       = aws_instance.nat.public_ip
}
