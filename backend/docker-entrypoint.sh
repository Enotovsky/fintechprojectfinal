#!/bin/sh
set -eu

echo "Waiting for database migrations to succeed..."

attempt=1
max_attempts=20
while [ "$attempt" -le "$max_attempts" ]; do
  if alembic upgrade head; then
    break
  fi

  if [ "$attempt" -eq "$max_attempts" ]; then
    echo "Alembic migration failed after $max_attempts attempts"
    exit 1
  fi

  echo "Migration attempt $attempt failed, retrying in 3 seconds..."
  attempt=$((attempt + 1))
  sleep 3
done

if [ ! -f "$MODEL_PATH" ]; then
  echo "Model artifact not found, training a fresh model..."
  python -m app.ml.train_model
fi

echo "Seeding demo data if needed..."
python scripts/seed_demo_data.py

exec uvicorn app.main:app --host 0.0.0.0 --port 8000
