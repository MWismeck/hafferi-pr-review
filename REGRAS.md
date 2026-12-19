# Review rules

Report only issues that block a merge:

- Security vulnerabilities: injection, path traversal, broken authentication or authorization.
- Secrets or credentials committed to the repository.
- Logic bugs that produce wrong results, including off-by-one and inverted conditions.
- Kubernetes manifests that weaken security: root or privileged containers, missing limits, mutable image tags, host access, unnecessary exposure.
- Terraform that weakens security: public network access to admin ports, public or unencrypted storage.
- Dependencies or base images with known vulnerabilities.

Ignore style, formatting, naming and anything a linter already enforces.
