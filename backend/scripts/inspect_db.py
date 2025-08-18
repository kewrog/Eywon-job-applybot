import os
import sqlite3
from pathlib import Path

from app.core.config import settings


def main():
    url = settings.DATABASE_URL
    print("DATABASE_URL:", url)

    if url.startswith("sqlite///"):
        # normalize in case of excessive slashes
        url = url.replace("sqlite///", "sqlite:///")

    if url.startswith("sqlite:///"):
        rel = url.replace("sqlite:///", "")
        path = Path(rel).resolve()
        print("DB path:", str(path))
        print("Exists:", path.exists())
        if path.exists():
            con = sqlite3.connect(str(path))
            cur = con.cursor()
            cur.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
            tables = [r[0] for r in cur.fetchall()]
            print("Tables:", tables)
            cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='alembic_version'")
            print("Has alembic_version:", cur.fetchone())
            con.close()
    else:
        print("Non-sqlite URL; not inspecting with sqlite3")


if __name__ == "__main__":
    # Ensure .env is honored by pydantic settings
    os.environ.setdefault("DATABASE_URL", settings.DATABASE_URL)
    main()
