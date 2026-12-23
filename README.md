# TeamBoard B2B Knowledge Base API

## Setup

1. Create a virtual environment and install dependencies:

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

2. Copy `.env.example` to `.env` and set a strong `DJANGO_SECRET_KEY` and
   `POSTGRES_PASSWORD`. Keep `.env` private; it is excluded from Git.

3. Start PostgreSQL:

   ```bash
   docker compose up -d postgres
   ```

   To connect with pgAdmin, register a server using host `127.0.0.1`, port
   `POSTGRES_PORT` from `.env`, database `POSTGRES_DB`, and the `POSTGRES_USER`
   and `POSTGRES_PASSWORD` values from `.env`.

4. Ensure `DB_ENGINE=django.db.backends.postgresql` and the database settings
   in `.env` are correct, then apply migrations:

   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

5. Seed the knowledge base:

   ```bash
   python manage.py seed_kb
   ```

6. Start the server:

   ```bash
   python manage.py runserver
   ```

The API is available at `http://127.0.0.1:8000/api/`.

## Postman scenarios

Import `TeamBoard.postman_collection.json` into Postman and set `baseUrl` if
your server uses another address. Run the requests in order. The registration
request creates a unique client and saves its access token and API key for the
later client scenarios. Before running the admin scenarios, set an admin
company's role to `admin` using the command below, then fill in the
`adminUsername` and `adminPassword` collection variables. The admin login
setup request saves the admin access token.

The final Postman request creates a zero-result query. To verify its
`QueryLog` row in pgAdmin, run:

```sql
SELECT company_id, search_term, results_count, queried_at
FROM api_querylog
WHERE search_term = 'teamboard-postman-no-match'
ORDER BY queried_at DESC;
```

## Administrator account

Create a Django admin account and set its password when prompted:

```bash
python manage.py createsuperuser
```

To grant that account access to the TeamBoard usage-summary endpoint, set its
company role to `admin` (replace `YOUR_ADMIN_USERNAME`):

```bash
python manage.py shell -c "from django.contrib.auth import get_user_model; u=get_user_model().objects.get(username='YOUR_ADMIN_USERNAME'); u.company.role='admin'; u.company.save(update_fields=['role'])"
```

Keep the administrator password in a password manager; do not add credentials
to this README or commit them to source control.

## API documentation

With the server running, open Swagger UI at
`http://127.0.0.1:8000/api/docs/`. The OpenAPI schema is available at
`http://127.0.0.1:8000/api/schema/`. Use the Swagger **Authorize** control to
enter a JWT as `Bearer <access-token>` for protected endpoints.
