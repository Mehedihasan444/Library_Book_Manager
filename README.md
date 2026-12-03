# Library Book Manager

A small book-management app with an AngularJS 1.8 frontend, a Flask REST API,
and SQLite storage. It supports searching and filtering books, CRUD operations,
and tracking borrowers.

## Features

- List books and search by title or author
- Filter by category and sort by title, author, category, year, or status
  by clicking the column headers (sort chips are shown on phones)
- Add, edit, and delete books
- Borrow and return books while tracking the borrower's name
- Validate required title and author fields and publication years from 1900
  through the current year
- Prevent borrowing an already borrowed book and deleting a borrowed book
- JSON API errors, CORS support, and loading/error indicators

## Install

Requirements: Python 3.12 (the version used by the backend Docker image).
The frontend has no package-install step; it loads AngularJS and Bootstrap
from CDNs, so the browser needs internet access.

From the repository root, install the backend dependencies:

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

If `python3 -m venv` reports that `ensurepip` is missing on Debian or
Ubuntu, install the venv package for your Python version (for example,
`python3.12-venv`), then rerun the commands:

```bash
sudo apt install python3.12-venv
```

## Seed sample books

With the virtual environment active and the working directory set to
`backend/`, run:

```bash
python seed.py
```

The script adds 10 sample books only when the database is empty; it skips
seeding if books already exist. The local SQLite database is
`backend/instance/library.db`.

For the Docker Compose database, first start the Compose app as described
below, then seed it from the repository root:

```bash
docker compose exec backend python seed.py
```

## Run the app locally

Start the backend from `backend/` with the virtual environment active:

```bash
python run.py
```

The API listens on `http://localhost:5000/api` by default. In a separate
terminal, serve the frontend:

```bash
cd frontend
python3 -m http.server 8000
```

Open [http://localhost:8000](http://localhost:8000). Keep both the frontend and
backend running; the frontend calls `http://localhost:5000/api`.

### Run with Docker Compose

From the repository root:

```bash
docker compose up --build
```

Open [http://localhost:8080](http://localhost:8080). The backend is available
at `http://localhost:5000`, and its SQLite data persists in the named
`backend-data` volume.

## Run the tests

With the backend virtual environment active, run from `backend/`:

```bash
pytest
```

## API

All endpoints are prefixed with `/api`.

| Method | Path | Purpose | Success |
| --- | --- | --- | --- |
| `GET` | `/books` | List books; optional `search`, `category`, `availability`, `sort`, and `order` | `200` |
| `POST` | `/books` | Create a book | `201` |
| `GET` | `/books/<id>` | Get a book | `200` |
| `PUT` | `/books/<id>` | Update a book | `200` |
| `DELETE` | `/books/<id>` | Delete an available book | `204` |
| `POST` | `/books/<id>/borrow` | Borrow an available book | `200` |
| `POST` | `/books/<id>/return` | Return a borrowed book | `200` |

Create and update requests use the following book fields:

```json
{
  "title": "Clean Code",
  "author": "Robert C. Martin",
  "category": "Technology",
  "published_year": 2008
}
```

Book responses include `id`, `title`, `author`, `category`,
`published_year`, `is_borrowed`, `borrower_name`, and `created_at`.
Borrow requests send `{"borrower_name": "Reader Name"}`. Validation errors and
other API errors use JSON objects such as `{"error": "Title is required"}`.

## Project structure

```text
backend/
  app/             Flask app, routes, services, models, and validators
  tests/           pytest tests
  seed.py          10-book sample data seeder
  Dockerfile
frontend/
  js/              AngularJS app, controllers, service, and components
  views/           Screens and partial templates
  Dockerfile
compose.yaml       Local frontend and backend services
```