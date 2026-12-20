feat(orders): let admins update order status

Adds `PATCH /orders/:id/status` (admin only). A pending order can become paid or cancelled; paid and cancelled are final and return 409. The update only applies if the status has not changed since it was read, so concurrent updates cannot overwrite each other.
