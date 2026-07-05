"""Optional Vercel build hook.

Vercel automatically runs collectstatic for Django. Migrations are intentionally
opt-in because preview deployments must not mutate the production database.
"""

import os


def main() -> None:
    should_migrate = os.getenv('RUN_MIGRATIONS_ON_BUILD', 'false').lower() == 'true'
    if not should_migrate:
        print('Skipping database migrations (RUN_MIGRATIONS_ON_BUILD is not true).')
        return

    migration_database_url = os.getenv('MIGRATION_DATABASE_URL')
    if migration_database_url:
        # Use Supabase direct/session connection for schema migrations rather
        # than the transaction pooler used by serverless runtime traffic.
        os.environ['DATABASE_URL'] = migration_database_url

    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

    import django
    from django.core.management import call_command

    django.setup()
    call_command('migrate', interactive=False)
    print('Database migrations completed.')


if __name__ == '__main__':
    main()
