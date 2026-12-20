feat(orders): filter orders by customer and status

Adds optional `customer` (case-insensitive partial match) and `status` query parameters to `GET /orders`. Pagination totals reflect the filtered result.
