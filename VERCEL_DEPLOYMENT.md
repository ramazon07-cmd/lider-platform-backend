# Lider Platformasi backend: Vercel + Supabase

## Architecture

- API: Django REST Framework on one Vercel Python Function
- Database: Supabase PostgreSQL
- Runtime connection: Supabase Transaction Pooler, port `6543`
- Migration connection: Supabase Session Pooler, port `5432`
- Authentication: Django + Simple JWT

## 1. Supabase

Create a project, click **Connect**, then copy both URLs:

1. **Transaction pooler** (port 6543) -> `DATABASE_URL`
2. **Session pooler** (port 5432) -> `MIGRATION_DATABASE_URL`

Percent-encode special characters in the password when necessary.

## 2. Vercel variables

Add these for Production:

```env
DJANGO_SECRET_KEY=...
DEBUG=False
ALLOWED_HOSTS=.vercel.app
DATABASE_URL=postgresql://...:6543/postgres
MIGRATION_DATABASE_URL=postgresql://...:5432/postgres
RUN_MIGRATIONS_ON_BUILD=true
CORS_ALLOWED_ORIGINS=https://YOUR-FRONTEND.vercel.app
CSRF_TRUSTED_ORIGINS=https://YOUR-FRONTEND.vercel.app
```

Deploy once with `RUN_MIGRATIONS_ON_BUILD=true`. After the first successful deploy, change it to `false` and redeploy. This prevents preview builds from changing the production schema.

## 3. Import and deploy

- Push this folder to a GitHub repository.
- Vercel -> Add New -> Project -> import the repository.
- Root Directory: repository root.
- Framework Preset: Vercel detects Django automatically.
- Do not add a custom Output Directory.
- Deploy.

Vercel detects `manage.py`, uses `config.wsgi:application`, runs Django `collectstatic`, and deploys the project as a Python Function.

## 4. Seed and superuser

After migrations, run locally against `MIGRATION_DATABASE_URL`:

```bash
cp .env.example .env
# Put the real Session Pooler URL in DATABASE_URL temporarily.
python manage.py seed_demo
python manage.py createsuperuser
```

You may also use `vercel pull` to fetch project variables into `.env.local`, then run:

```bash
DATABASE_URL="$MIGRATION_DATABASE_URL" python manage.py seed_demo
DATABASE_URL="$MIGRATION_DATABASE_URL" python manage.py createsuperuser
```

## 5. URLs

```text
/api/health/
/api/docs/
/admin/
/api/v1/projects/
```

## Important media note

Vercel's local filesystem is not persistent for uploaded media. Database and API operations work, but avatar, project cover, certificate, and proof uploads should be moved to Supabase Storage before production upload usage.
