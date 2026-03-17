output "vpc_id" {
  description = "The ID of the VPC"
  value       = aws_vpc.main.id
}

output "vpc_cidr_block" {
  description = "The CIDR block of the VPC"
  value       = aws_vpc.main.cidr_block
}

output "vpc_arn" {
  description = "The ARN of the VPC"
  value       = aws_vpc.main.arn
}

output "instance_id" {
  description = "The EC2 instance ID — used by the Bedrock agent to restart this instance"
  value       = aws_instance.app.id
}

output "instance_public_ip" {
  description = "Public IP for SSH access"
  value       = aws_instance.app.public_ip
}
