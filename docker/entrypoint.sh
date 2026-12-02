#!/bin/sh
set -e
mkdir -p /app/media/vehicles /app/media/documents
chown -R appuser:appuser /app/media
gosu appuser python manage.py migrate --noinput
gosu appuser python manage.py seed
exec gosu appuser "$@"
