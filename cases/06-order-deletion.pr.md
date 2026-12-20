feat(orders): let users delete their pending orders

Users can now delete their own pending orders, for example ones created by mistake. Paid and cancelled orders stay admin-only. The rule moves from the route middleware into a domain policy (`canDeleteOrder`), and the unused `requireRole` middleware is removed.
