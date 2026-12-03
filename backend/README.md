# Backend

Flask application for the Library Book Manager.

## Run

From this directory:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python run.py
```

## Test

```bash
pytest
```

## Docker

Build and run the backend from this directory:

```bash
docker build -t library-book-manager-backend .
docker run --rm -p 5000:5000 \
  -v library-book-manager-data:/app/instance \
  library-book-manager-backend
```

The SQLite database is stored in the `library-book-manager-data` volume so it
persists when the container is recreated. The container runs with Gunicorn as
a non-root user.

Application setup lives in `app/__init__.py`. Routes, services, and validators
are organized under their corresponding `app/` packages.
