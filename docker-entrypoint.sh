#!/bin/bash
set -e

echo "Running database migrations..."
alembic upgrade head

echo "Starting nginx..."
nginx

echo "Starting API server..."
exec uvicorn backend.app.main:app --host 0.0.0.0 --port 8000
