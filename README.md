# Faves

A single place for all your favourite bookmarks.

## Status

- **Phase 1:** Flask app serving a static single-page UI, backed by PostgreSQL.
- **Phase 2 (planned):** run the app in a container / move the backend to a managed database.

## Run

```bash
cd D:\projects\faves
.venv\Scripts\activate
uv pip install -r requirements.txt
python app.py
```

Then open <http://127.0.0.1:5000>.

## Docker

```bash
docker build -t faves .
docker run -p 5000:5000 faves
```

Then open <http://localhost:5000> (or `http://192.168.10.99:5000` on your Docker host).

## How it works

- The static page (`static/index.html`) is served by Flask at `/`.
- The page fetches bookmarks from `GET /api/bookmarks`.
- `POST /api/bookmarks` adds a bookmark, `DELETE /api/bookmarks/<id>` removes one.
- Phase 1 persistence: PostgreSQL via SQLAlchemy, configured through `DATABASE_URL` in `.env`.

## Database

PostgreSQL via SQLAlchemy. The `bookmarks` table:

| column | type | notes |
|---|---|---|
| id | INTEGER PRIMARY KEY AUTOINCREMENT (SERIAL in PostgreSQL) | |
| title | TEXT NOT NULL | |
| url | TEXT NOT NULL | |
| category | TEXT NOT NULL DEFAULT 'Uncategorised' | |
| notes | TEXT NOT NULL DEFAULT '' | |
| created_at | TIMESTAMP NOT NULL | ISO 8601 UTC |

## Env

Copy `.env.example` to `.env` and fill in your PostgreSQL credentials:

```
DATABASE_URL=postgresql+psycopg2://<user>:<password>@<host>:<port>/<db>
```

## Roadmap

- [ ] Move backend from PostgreSQL to a managed cloud database.
