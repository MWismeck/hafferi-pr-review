feat(k8s): purge old cancelled orders nightly

Adds an `orders-cleanup` CronJob that runs at 03:30 and deletes cancelled orders older than 90 days with `psql`, reusing the `orders-api` database secret. Jobs do not overlap and time out after 15 minutes.
