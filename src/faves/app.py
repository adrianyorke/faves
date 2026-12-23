"""Faves – a single place for all your favourite bookmarks.

Phase 1: Flask app serving a static single-page UI, backed by PostgreSQL.

Phase 2: run the same app in a container / later move the backend to PostgreSQL.
"""

import os
import re
from datetime import datetime, timezone
from pathlib import Path

from flask import Flask, jsonify, request, send_from_directory
from sqlalchemy import Column, create_engine, DateTime, Integer, String, Text
from sqlalchemy.orm import declarative_base, sessionmaker

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent

# The .env file lives at the project root (two levels above this package),
# not relative to the current working directory.
load_dotenv(BASE_DIR.parents[1] / ".env")

app = Flask(__name__)

PG_HOST = os.environ.get("PG_HOST", "localhost")
PG_PORT = os.environ.get("PG_PORT", "5432")
PG_SCHEMA = os.environ.get("PG_SCHEMA", "public")
PG_DATABASE = os.environ.get("PG_DATABASE", "faves")
PG_USER = os.environ.get("PG_USER", "postgres")
PG_PASS = os.environ.get("PG_PASS", "postgres")

DATABASE_URL = os.environ.get("DATABASE_URL") or (
    f"postgresql+psycopg2://{PG_USER}:{PG_PASS}@{PG_HOST}:{PG_PORT}/{PG_DATABASE}"
)

engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    connect_args={"options": f"-csearch_path={PG_SCHEMA}"},
)
SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
Base = declarative_base()


class Bookmark(Base):
    __tablename__ = "bookmarks"
    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String, nullable=False)
    url = Column(String, nullable=False)
    category = Column(String, nullable=False, default="Other")
    notes = Column(Text, nullable=False, default="")
    created_at = Column(DateTime, nullable=False, default=lambda: datetime.now(timezone.utc))


class Category(Base):
    __tablename__ = "category"
    name = Column(String, primary_key=True)
    sort_order = Column(Integer, nullable=False, default=1)


def _normalise_url(raw: str) -> str:
    url = raw.strip()
    if not url:
        raise ValueError("URL is required")
    if not re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*://", url):
        url = f"https://{url}"
    return url


def _ensure_category(db, name: str) -> None:
    """Ensure a category row exists, assigning the next sort order if it is new."""
    name = (name or "").strip()
    if not name or name == "Other":
        return
    if not db.query(Category).filter_by(name=name).first():
        last = db.query(Category).order_by(Category.sort_order.desc()).first()
        db.add(Category(name=name, sort_order=(last.sort_order or 0) + 1))


def _seed_categories() -> None:
    """Seed the category table: News first, then any categories already in use."""
    db = SessionLocal()
    try:
        if not db.query(Category).filter_by(name="News").first():
            db.add(Category(name="News", sort_order=1))
        db.commit()

        used = sorted({b.category for b in db.query(Bookmark).all() if b.category} - {"Other"})
        known = {c.name for c in db.query(Category).all()}
        next_order = max((c.sort_order for c in db.query(Category).all()), default=0) + 1
        for name in used:
            if name in known:
                continue
            db.add(Category(name=name, sort_order=next_order))
            next_order += 1

        db.commit()
    finally:
        db.close()


@app.get("/")
def index():
    return send_from_directory(BASE_DIR / "static", "index.html")


@app.get("/api/bookmarks")
def get_bookmarks():
    db = SessionLocal()
    try:
        rows = db.query(Bookmark).all()
        bookmarks = [
            {
                "id": b.id,
                "title": b.title,
                "url": b.url,
                "category": b.category,
                "notes": b.notes,
                "created_at": b.created_at.isoformat() if b.created_at else None,
            }
            for b in rows
        ]
        categories = [
            {"name": c.name, "sort_order": c.sort_order}
            for c in db.query(Category).order_by(Category.sort_order.asc(), Category.name.asc()).all()
        ]
        return jsonify({"bookmarks": bookmarks, "categories": categories})
    finally:
        db.close()


@app.post("/api/bookmarks")
def add_bookmark():
    payload = request.get_json(silent=True) or {}
    title = str(payload.get("title") or "").strip()
    category = str(payload.get("category") or "").strip() or "Other"
    notes = str(payload.get("notes") or "").strip()

    if not title:
        return jsonify({"error": "Title is required"}), 400

    try:
        url = _normalise_url(str(payload.get("url") or ""))
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400

    created_at = datetime.now(timezone.utc)
    db = SessionLocal()
    try:
        bookmark = Bookmark(
            title=title,
            url=url,
            category=category,
            notes=notes,
            created_at=created_at,
        )
        _ensure_category(db, category)
        db.add(bookmark)
        db.commit()
        db.refresh(bookmark)
        return (
            jsonify(
                {
                    "id": bookmark.id,
                    "title": bookmark.title,
                    "url": bookmark.url,
                    "category": bookmark.category,
                    "notes": bookmark.notes,
                    "created_at": (bookmark.created_at.isoformat() if bookmark.created_at else None),
                }
            ),
            201,
        )
    finally:
        db.close()


@app.put("/api/bookmarks/<string:bookmark_id>")
def update_bookmark(bookmark_id: str):
    db = SessionLocal()
    try:
        try:
            bookmark_id_int = int(bookmark_id)
        except (ValueError, TypeError):
            return jsonify({"error": "Bookmark not found"}), 404
        bookmark = db.get(Bookmark, bookmark_id_int)
        if not bookmark:
            return jsonify({"error": "Bookmark not found"}), 404

        payload = request.get_json(silent=True) or {}
        title = str(payload.get("title") or "").strip()
        if not title:
            return jsonify({"error": "Title is required"}), 400

        url = _normalise_url(str(payload.get("url") or ""))
        category = str(payload.get("category") or "").strip() or "Other"
        notes = str(payload.get("notes") or "").strip()

        _ensure_category(db, category)
        bookmark.title = title
        bookmark.url = url
        bookmark.category = category
        bookmark.notes = notes

        db.commit()
        db.refresh(bookmark)
        return jsonify(
            {
                "id": bookmark.id,
                "title": bookmark.title,
                "url": bookmark.url,
                "category": bookmark.category,
                "notes": bookmark.notes,
                "created_at": (bookmark.created_at.isoformat() if bookmark.created_at else None),
            }
        )
    finally:
        db.close()


@app.delete("/api/bookmarks/<string:bookmark_id>")
def delete_bookmark(bookmark_id: str):
    db = SessionLocal()
    try:
        try:
            bookmark_id_int = int(bookmark_id)
        except (ValueError, TypeError):
            return jsonify({"error": "Bookmark not found"}), 404
        bookmark = db.get(Bookmark, bookmark_id_int)
        if not bookmark:
            return jsonify({"error": "Bookmark not found"}), 404
        db.delete(bookmark)
        db.commit()
        return jsonify({"ok": True})
    finally:
        db.close()


def main() -> None:
    Base.metadata.create_all(engine)
    _seed_categories()
    app.run(host="0.0.0.0", port=5000, debug=False)


if __name__ == "__main__":
    main()
