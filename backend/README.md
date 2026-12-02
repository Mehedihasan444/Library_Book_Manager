# Backend

Flask application for the Library Book Manager.

## Run

From this directory:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python run.py
```

## Test

```bash
pytest
```

Application setup lives in `app/__init__.py`. Routes, services, and validators
are organized under their corresponding `app/` packages.
