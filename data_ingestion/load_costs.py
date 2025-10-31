from __future__ import annotations
import hashlib
from pathlib import Path
from typing import Tuple
import re
import pandas as pd
from db.schema import get_connection, ensure_schema

ROOT = Path(__file__).resolve().parents[1]
DATASET_PATH = ROOT / "Dataset2.csv"


def compute_checksum(path: Path) -> str:
	m = hashlib.md5()
	with open(path, 'rb') as f:
		for chunk in iter(lambda: f.read(8192), b''):
			m.update(chunk)
	return m.hexdigest()


def parse_year(label: str) -> int:
	# Expected like "Cost of Production C2 - 2013-14" -> store 2014 (ending FY)
	m = re.search(r"(\d{4})\s*-\s*(\d{2,4})", label)
	if m:
		start, end = m.group(1), m.group(2)
		if len(end) == 2:
			end_year = 2000 + int(end)
		else:
			end_year = int(end)
		return end_year
	# Fallback: any 4-digit year present
	m2 = re.search(r"(19|20)\d{2}", label)
	if m2:
		return int(m2.group(0))
	raise ValueError(f"Could not parse year from label: {label}")


def normalize_text(s: str) -> str:
	if not isinstance(s, str):
		return s
	return " ".join(s.split()).strip()


def load_and_store() -> Tuple[int, int]:
	conn = get_connection()
	ensure_schema(conn)
	checksum = compute_checksum(DATASET_PATH)
	cur = conn.cursor()
	cur.execute(
		"INSERT INTO data_source(name, version, path, checksum) VALUES(?,?,?,?)",
		("MoAFW State-wise & Crop-wise Cost of Production (C2)", "2013-14 to 2017-18", str(DATASET_PATH), checksum),
	)
	source_id = cur.lastrowid
	cur.execute(
		"INSERT INTO dataset(source_id, table_name, description) VALUES(?,?,?)",
		(source_id, "crop_cost_c2", "Cost of production C2 by state, crop, year"),
	)

	df = pd.read_csv(DATASET_PATH)
	id_vars = ["Crop", "State"]
	value_vars = [c for c in df.columns if c not in id_vars]
	long_df = df.melt(id_vars=id_vars, value_vars=value_vars, var_name="cost_label", value_name="c2_cost")
	long_df["year"] = long_df["cost_label"].apply(parse_year)
	long_df = long_df.drop(columns=["cost_label"]).dropna(subset=["c2_cost"])\
		.rename(columns={"Crop": "crop", "State": "state"})
	# Normalize text keys and types
	long_df["state"] = long_df["state"].astype(str).apply(normalize_text)
	long_df["crop"] = long_df["crop"].astype(str).apply(normalize_text)
	long_df["year"] = pd.to_numeric(long_df["year"], errors="coerce").astype(int)

	rows = [tuple(x) for x in long_df[["state", "crop", "year", "c2_cost"]].itertuples(index=False, name=None)]
	cur.executemany(
		"REPLACE INTO crop_cost_c2(state, crop, year, c2_cost) VALUES(?,?,?,?)",
		rows,
	)
	conn.commit()
	return source_id, len(rows)

if __name__ == "__main__":
	src_id, n = load_and_store()
	print(f"Loaded cost rows: {n} (source_id={src_id})")
