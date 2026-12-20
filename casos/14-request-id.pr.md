feat(http): add request ids and access logs

Every response now carries an `X-Request-Id`. A valid incoming id (8 to 64 word characters or dashes) is kept so traces line up with the edge proxy; anything else is replaced by a UUID. Each request writes one JSON access log line (method, path without query string, status, duration), and 500 responses include the request id.
