#!/bin/sh
set -e

echo "Waiting for database and running migrations..."
alembic upgrade head

# Platforms like Render assign a dynamic port via $PORT and expect the app
# to bind to it (fixed ports are rejected). Local docker-compose doesn't
# set $PORT, so this only kicks in on such platforms, and only for the
# actual web server -- the Celery worker's dockerCommand doesn't start
# with "uvicorn" so it's untouched.
if [ -n "$PORT" ] && [ "$1" = "uvicorn" ]; then
    echo "Starting server on \$PORT=$PORT..."
    exec uvicorn app.main:app --host 0.0.0.0 --port "$PORT"
fi

echo "Starting server..."
exec "$@"
