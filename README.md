# Faves

A single place for all your favourite bookmarks.

## Status

- **Phase 1:** Flask app serving a static single-page UI, backed by SQLite (`faves.db`).
- **Phase 2 (planned):** move the backend to PostgreSQL / run the app in a container.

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

Then open <http://localhost:5000>.

## How it works

- The static page (`static/index.html`) is served by Flask at `/`.
- The page fetches bookmarks from `GET /api/bookmarks`.
- `POST /api/bookmarks` adds a bookmark, `DELETE /api/bookmarks/<id>` removes one.
- Phase 1 persistence: SQLite database file (`faves.db`).

## Database

SQLite via Python's stdlib `sqlite3` module — no external database required, and a good fit when running inside a container.

`bookmarks` table:

| column | type | notes |
|---|---|---|
| id | INTEGER PRIMARY KEY AUTOINCREMENT | |
| title | TEXT NOT NULL | |
| url | TEXT NOT NULL | |
| category | TEXT NOT NULL DEFAULT 'Uncategorised' | |
| notes | TEXT NOT NULL DEFAULT '' | |
| created_at | TEXT NOT NULL | ISO 8601 UTC |

## Roadmap

- [ ] Move backend from SQLite to PostgreSQL.
