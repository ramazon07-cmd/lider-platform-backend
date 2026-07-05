# Lider Platformasi Backend

Django REST Framework backend prepared for **Vercel Functions + Supabase PostgreSQL**.

## Local start

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

## API

- Health: `/api/health/`
- Swagger: `/api/docs/`
- Admin: `/admin/`
- API root: `/api/v1/`

## Vercel deployment

See [VERCEL_DEPLOYMENT.md](VERCEL_DEPLOYMENT.md).

Key production values:

- `DATABASE_URL`: Supabase Transaction Pooler, port `6543`
- `MIGRATION_DATABASE_URL`: Supabase Session Pooler, port `5432`
- `DJANGO_SECRET_KEY`: long random secret
- `CORS_ALLOWED_ORIGINS`: frontend Vercel URL
