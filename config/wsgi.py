"""
WSGI config for config project.
"""

import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

application = get_wsgi_application()


def _bootstrap():
    """Prepare the hosted database on a cold start (idempotent, safe with races)."""
    if not (os.environ.get("VERCEL") or os.environ.get("DATABASE_URL")):
        return
    try:
        from django.core.management import call_command
        from django.db import connection

        lock_id = 918273645
        with connection.cursor() as cur:
            cur.execute("SELECT pg_advisory_lock(%s)", [lock_id])
        try:
            call_command("migrate", interactive=False, verbosity=0)
            call_command("seed_demo", verbosity=0)
        finally:
            with connection.cursor() as cur:
                cur.execute("SELECT pg_advisory_unlock(%s)", [lock_id])
    except Exception as exc:  # never take the site down because init failed
        print("startup init failed:", exc)


_bootstrap()
