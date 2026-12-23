# Faves

A single place for all your favourite bookmarks.

## Status

- **Phase 1:** Flask app serving a static single-page UI, backed by PostgreSQL.
- **Phase 2 (planned):** run the app in a container / move the backend to a managed database.

## Run

Requires Python 3.13 (see `.python-version` / `pyproject.toml`).

```bash
cd D:\projects\faves
py -3.13 -m venv .venv
.venv\Scripts\activate
uv pip install -r requirements.txt
$env:PYTHONPATH = "src"
python -m faves
```

Alternatively, `pip install .` (or `uv pip install .`) installs the `faves` package from `src/`, after which `python -m faves` works without setting `PYTHONPATH`.

Then open <http://127.0.0.1:5000>.

## Docker

Build and run the app in a container:

```bash
docker build -t faves .
docker run -p 5000:5000 faves
```

Then open <http://localhost:5000> (or `http://192.168.10.99:5000` on your Docker host).

**Important:** `.env` is excluded from the Docker build (`.dockerignore`), so the container won't pick up your PostgreSQL credentials automatically. Pass them at runtime:

```bash
docker run -p 5000:5000 \
  -e PG_HOST=192.168.10.99 \
  -e PG_PORT=5432 \
  -e PG_DATABASE=faves \
  -e PG_USER=faves_user \
  -e PG_PASS=change_me \
  -e PG_SCHEMA=faves \
  faves
```

Or pass the env file directly with Docker's `--env-file` flag (recommended):

```bash
docker run -p 5000:5000 --env-file /d/projects/faves/.env faves
```

The app will then connect to PostgreSQL on the Docker host at `192.168.10.99:5432`.

## Docker Compose (recommended)

```bash
docker compose up -d
```

Then open <http://localhost:5000> (or `http://192.168.10.99:5000` on your Docker host).

To stop:

```bash
docker compose down
```

Since Docker is running on the same host as this project, the simplest way to run on the Docker server is to build and run locally — no GitHub push/pull required. If you prefer the Git-based flow (push to GitHub, then clone/build on the Docker host), that works too, but `.env` is gitignored, so you'd still need to pass the credentials via `-e` flags or mount the file.

## Formatting

Python code is formatted with [Black](https://black.readthedocs.io/), enforced by the `Black` GitHub Actions workflow (`.github/workflows/black.yml`) on every push and pull request. To format locally before pushing:

```bash
uvx black@25.9.0 .
```

## How it works

- The static page (`src/faves/static/index.html`) is served by Flask at `/`.
- The page fetches bookmarks and their categories from `GET /api/bookmarks` (the response includes `categories`, each with a `sort_order`).
- `POST /api/bookmarks` adds a bookmark, `DELETE /api/bookmarks/<id>` removes one.
- Phase 1 persistence: PostgreSQL via SQLAlchemy, configured through `DATABASE_URL` in `.env`.

## Database

PostgreSQL via SQLAlchemy. The `bookmarks` table:

| column | type | notes |
|---|---|---|
| id | INTEGER PRIMARY KEY AUTOINCREMENT (SERIAL in PostgreSQL) | |
| title | TEXT NOT NULL | |
| url | TEXT NOT NULL | |
| category | TEXT NOT NULL DEFAULT 'Other' | |
| notes | TEXT NOT NULL DEFAULT '' | |
| created_at | TIMESTAMP NOT NULL | ISO 8601 UTC |

The `category` table:

| column | type | notes |
|---|---|---|
| name | TEXT PRIMARY KEY | Category name (e.g. News, Development). |
| sort_order | INTEGER NOT NULL | Position of the category on the main page, numbered from 1. `News` is seeded with sort order 1. |

## Env

Copy `.env.example` to `.env` and fill in your PostgreSQL credentials:

```
DATABASE_URL=postgresql+psycopg2://<user>:<password>@<host>:<port>/<db>
```

## Roadmap

- [ ] Move backend from PostgreSQL to a managed cloud database.
