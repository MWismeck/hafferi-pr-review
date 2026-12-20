feat(files): serve files from nested folders

Exports are now organized by month (for example `exports/2026-12/orders.csv`), so `GET /files/*path` accepts nested paths instead of a single file name. Each path segment is validated, and folders return 404.
