#!/bin/sh
set -e

# Never run makemigrations in production — it invents index renames that break migrate.
python manage.py migrate --noinput
python manage.py collectstatic --noinput
# Ensure only the named FlowOps operators; never load local demo admins in production.
# Creation needs a separate password secret for each missing account. Existing
# passwords are preserved. The command skips accounts whose secret is not set.
if [ "${ENSURE_FLOWOPS_ADMINS_ON_BOOT:-0}" = "1" ]; then
  python manage.py ensure_flowops_admins
fi
python manage.py seed_tree_projects || echo "seed_tree_projects skipped"
python manage.py sync_calendar_observances || echo "sync_calendar_observances skipped"
PORT="${PORT:-8000}"
exec daphne -b 0.0.0.0 -p "$PORT" auth.asgi:application
