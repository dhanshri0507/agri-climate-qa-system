from __future__ import annotations
import hashlib
from pathlib import Path
from typing import Tuple
import pandas as pd
from db.schema import get_connection, ensure_schema
from utils.state_mapping import map_subdivision_to_state

ROOT = Path(__file__).resolve().parents[1]
DATASET_PATH = ROOT / "Dataset1.csv"


def compute_checksum(path: Path) -> str:
	m = hashlib.md5()
	with open(path, 'rb') as f:
		for chunk in iter(lambda: f.read(8192), b''):
			m.update(chunk)
	return m.hexdigest()


def normalize_state(name: str) -> str:
	if not isinstance(name, str):
		return name
	return " ".join(map_subdivision_to_state(name).split()).strip()


def load_and_store() -> Tuple[int, int]:
	conn = get_connection()
	ensure_schema(conn)
	# provenance record
	checksum = compute_checksum(DATASET_PATH)
	cur = conn.cursor()
	cur.execute(
		"INSERT INTO data_source(name, version, path, checksum) VALUES(?,?,?,?)",
		("IMD Sub-Divisional Monthly Rainfall", "1901-2017", str(DATASET_PATH), checksum),
	)
	source_id = cur.lastrowid
	cur.execute(
		"INSERT INTO dataset(source_id, table_name, description) VALUES(?,?,?)",
		(source_id, "rainfall_state_year", "Annual rainfall aggregated to state-year"),
	)

	df = pd.read_csv(DATASET_PATH)
	# Keep only needed columns
	needed = ["SUBDIVISION", "YEAR", "ANNUAL"]
	df = df[needed].copy()
	# Drop rows with missing year or annual
	df = df.dropna(subset=["YEAR", "ANNUAL"])
	# Map subdivision to normalized state
	df["state"] = df["SUBDIVISION"].astype(str).apply(normalize_state)
	# Ensure integer year
	df["YEAR"] = pd.to_numeric(df["YEAR"], errors="coerce").astype("Int64")
	df = df.dropna(subset=["YEAR"]).copy()
	# Aggregate multiple subdivisions per state by mean annual rainfall
	agg = (
		df.groupby(["state", "YEAR"], as_index=False)["ANNUAL"].mean()
		.rename(columns={"YEAR": "year", "ANNUAL": "annual_rainfall"})
	)
	agg["year"] = agg["year"].astype(int)

	# Load into SQLite
	rows = [tuple(x) for x in agg[["state", "year", "annual_rainfall"]].itertuples(index=False, name=None)]
	cur.executemany(
		"REPLACE INTO rainfall_state_year(state, year, annual_rainfall) VALUES(?,?,?)",
		rows,
	)
	conn.commit()
	return source_id, len(rows)

if __name__ == "__main__":
	src_id, n = load_and_store()
	print(f"Loaded rainfall rows: {n} (source_id={src_id})")
