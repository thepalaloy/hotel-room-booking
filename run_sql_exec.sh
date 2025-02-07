#!/bin/sh

docker compose exec flask python3 manage.py create_db

docker compose exec flask python3 manage.py seed_db

docker compose exec db psql --username=hello_flask --dbname=hello_flask_dev