output "exports_bucket" {
  value = aws_s3_bucket.exports.id
}

output "api_security_group_id" {
  value = aws_security_group.api.id
}
