feat(terraform): add a bastion host for database maintenance

Adds a small Amazon Linux 2023 bastion in the public subnet so the team can reach the database for maintenance without exposing it. IMDSv2 is required, the root volume is encrypted, and egress is limited to the VPC.
