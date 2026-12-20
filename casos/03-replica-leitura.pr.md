feat(db): route reads to a read replica

Listing and lookups now go to a read replica, while writes stay on the primary. Database defaults (replica URL, pool size, statement timeout) live in `config/default.json`, and `DATABASE_READ_URL` and `DB_POOL_SIZE` override them per environment. Docker Compose points the replica at the local database.
