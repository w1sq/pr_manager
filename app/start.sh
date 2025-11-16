#!/bin/sh
set -e

echo "Waiting for database to be ready..."
sleep 2

echo "Running migrations..."
cd /app
alembic upgrade head

echo "Starting application..."
exec uvicorn src.main:app --host 0.0.0.0 --port ${APP_PORT:-8000}
