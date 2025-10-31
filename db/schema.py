import sqlite3
from pathlib import Path
from typing import Optional

DB_PATH = Path("samarth.db")

SCHEMA_SQL = """
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS data_source (
	id INTEGER PRIMARY KEY AUTOINCREMENT,
	name TEXT NOT NULL,
	version TEXT,
	path TEXT,
	checksum TEXT,
	loaded_at TEXT DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS dataset (
	id INTEGER PRIMARY KEY AUTOINCREMENT,
	source_id INTEGER NOT NULL REFERENCES data_source(id) ON DELETE CASCADE,
	table_name TEXT NOT NULL,
	description TEXT
);

CREATE TABLE IF NOT EXISTS rainfall_state_year (
	state TEXT NOT NULL,
	year INTEGER NOT NULL,
	annual_rainfall REAL,
	PRIMARY KEY (state, year)
);

CREATE TABLE IF NOT EXISTS crop_cost_c2 (
	state TEXT NOT NULL,
	crop TEXT NOT NULL,
	year INTEGER NOT NULL,
	c2_cost REAL,
	PRIMARY KEY (state, crop, year)
);

CREATE TABLE IF NOT EXISTS query_log (
	id INTEGER PRIMARY KEY AUTOINCREMENT,
	question TEXT,
	parsed_json TEXT,
	sql_executed TEXT,
	created_at TEXT DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS query_log_source (
	query_id INTEGER REFERENCES query_log(id) ON DELETE CASCADE,
	source_id INTEGER REFERENCES data_source(id) ON DELETE CASCADE
);
"""


def get_connection(db_path: Optional[Path] = None) -> sqlite3.Connection:
	conn = sqlite3.connect(str((db_path or DB_PATH).absolute()))
	return conn


def ensure_schema(conn: sqlite3.Connection) -> None:
	cur = conn.cursor()
	cur.executescript(SCHEMA_SQL)
	conn.commit()
