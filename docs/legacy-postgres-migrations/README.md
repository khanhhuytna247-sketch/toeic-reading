# Legacy PostgreSQL migrations (archived)

These 5 Alembic revisions come unmodified from Full Stack FastAPI Template 0.12.0.
They were moved here, outside `backend/app/alembic/versions/`, when the project
switched to Microsoft SQL Server. Alembic does not load them any more; they are
kept for reference and their full history is in git (baseline commit).

| Revision | Purpose | Why it cannot run on SQL Server |
|---|---|---|
| `e2412789c190` | Create `user` and `item` (integer ids) | `String()` without length becomes `VARCHAR(max)`, which SQL Server cannot index (`ix_user_email` unique) |
| `9c0a54914c78` | Set `VARCHAR(255)` lengths | SQL Server cannot alter the type of a column used by an index |
| `d98dd8ec85a3` | Integer ids to UUID | PostgreSQL only: `CREATE EXTENSION "uuid-ossp"`, `uuid_generate_v4()`, `postgresql.UUID`, sequences |
| `1a31ce608336` | `ON DELETE CASCADE` for `item.owner_id` | Drops the PostgreSQL-generated constraint name `item_owner_id_fkey` |
| `fe56fa70289e` | Add `created_at` | Portable, but depends on the revisions above |

The chain only upgraded existing PostgreSQL data. A new SQL Server database
starts from the SQL Server baseline revision in `backend/app/alembic/versions/`,
which creates the same `user` and `item` tables plus the TOEIC tables.
