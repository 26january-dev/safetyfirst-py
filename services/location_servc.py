import sqlite3
from pathlib import Path

DB_PATH = (
    Path(__file__).resolve().parents[1]
    / "database"
    / "indonesia_regions_kemendagri.db"
)
conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()
cursor.execute("""
    SELECT
        village.code,
        villages.name AS village,
        dist
""")

# def search_location(location):
