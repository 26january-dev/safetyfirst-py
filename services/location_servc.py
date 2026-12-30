import sqlite3
from pathlib import Path

DB_PATH = (
    Path(__file__).resolve().parents[1]
    / "database"
    / "indonesia_regions_kemendagri.db"
)

def search_location(location):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT
            villages.code,
            villages.name AS village,
            districts.name AS district,
            regencies.name AS city,
            provinces.name AS province
        FROM villages
        JOIN districts
            ON villages.district_id = districts.id
        JOIN regencies
            ON districts.regency_id = regencies.id
        JOIN provinces
            ON regencies.province_id = provinces.id

        WHERE villages.name LIKE ?
    """, (f"%{location}",))
    results = cursor.fetchall()
    conn.close()
    return results