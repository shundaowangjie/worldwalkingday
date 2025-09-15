#!/bin/bash
source venv/bin/activate || python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
export FLASK_APP=app
export FLASK_ENV=development
export ADMIN_USER=${ADMIN_USER:-admin}
export ADMIN_PASS=${ADMIN_PASS:-changeme}
flask init-db
flask run --host=0.0.0.0 --port=5000
