feat(files): sign downloaded files

File downloads now carry an RSA-SHA256 signature in `X-Signature` and the key id in `X-Signature-Key-Id`, so clients can verify that exports were not altered in transit. The public key for verification is in `config/keys/signing-key.pub.pem`.
