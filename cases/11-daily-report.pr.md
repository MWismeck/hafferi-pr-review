feat(orders): add a daily totals report

Adds `GET /orders/report?from=&to=`, which returns the number of orders and the amount per UTC day, for ranges of up to 92 days. Dates are parsed with moment, pinned to an exact version.
