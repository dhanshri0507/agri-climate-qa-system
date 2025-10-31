from __future__ import annotations
import json
import re
from typing import Dict, Optional, Tuple
import sqlite3
import streamlit as st
import pandas as pd
import plotly.express as px

from db.schema import get_connection, ensure_schema

# --- Lightweight NLP Parsing ---
STATES = [
	"Andhra Pradesh","Arunachal Pradesh","Assam","Bihar","Chhattisgarh","Delhi","Goa","Gujarat","Haryana","Himachal Pradesh","Jammu & Kashmir","Jharkhand","Karnataka","Kerala","Madhya Pradesh","Maharashtra","Manipur","Meghalaya","Mizoram","Nagaland","Odisha","Punjab","Rajasthan","Sikkim","Tamil Nadu","Telangana","Tripura","Uttar Pradesh","Uttarakhand","West Bengal","Andaman & Nicobar Islands","Lakshadweep","Puducherry","Chandigarh"]

CROPS = [
	"Arhar","Bajra","Barley","Cotton","Gram","Groundnut","Jowar","Maize","Masur","Moong","Paddy","Ragi","Rapeseed & Mustard","Sugarcane","Sunflower","Wheat"]

YEAR_PATTERN = re.compile(r"\b(?:19|20)\d{4}\b|\b(?:19|20)\d{2}\b")


def parse_question(q: str) -> Dict:
	q_l = q.lower()
	state = next((s for s in STATES if s.lower() in q_l), None)
	crop = next((c for c in CROPS if c.lower() in q_l), None)
	# Extract full 4-digit years like 2013, 2018
	years = [int(y) for y in re.findall(r"\b(?:19|20)\d{2}\b", q)]
	# intents
	if any(k in q_l for k in ["trend", "over time"]):
		intent = "trend"
	elif any(k in q_l for k in ["average", "avg", "mean"]):
		intent = "average"
	elif any(k in q_l for k in ["correlat", "relation", "impact"]):
		intent = "correlation"
	else:
		intent = "lookup"
	return {"state": state, "crop": crop, "years": years, "intent": intent}


def run_sql(conn: sqlite3.Connection, sql: str, params: Tuple = ()) -> pd.DataFrame:
	return pd.read_sql_query(sql, conn, params=params)


def log_query(conn: sqlite3.Connection, question: str, parsed: Dict, sql: str) -> None:
	cur = conn.cursor()
	cur.execute(
		"INSERT INTO query_log(question, parsed_json, sql_executed) VALUES(?,?,?)",
		(question, json.dumps(parsed), sql),
	)
	conn.commit()


def answer_query(conn: sqlite3.Connection, question: str, parsed: Dict) -> Tuple[str, Optional[pd.DataFrame], Optional[Dict]]:
	state, crop, years, intent = parsed.get("state"), parsed.get("crop"), parsed.get("years"), parsed.get("intent")
	citation = {
		"sources": [
			{"name": "IMD Sub-Divisional Monthly Rainfall", "version": "1901-2017"},
			{"name": "MoAFW State-wise & Crop-wise Cost of Production (C2)", "version": "2013-14 to 2017-18"},
		]
	}
	if intent == "trend" and state and crop:
		sql = (
			"SELECT r.year, r.annual_rainfall, c.c2_cost FROM rainfall_state_year r "
			"JOIN crop_cost_c2 c ON r.state=c.state AND r.year=c.year "
			"WHERE r.state=? AND c.crop=? ORDER BY r.year"
		)
		log_query(conn, question, parsed, sql)
		df = run_sql(conn, sql, (state, crop))
		msg = f"Trend for {crop} C2 and rainfall in {state}"
		return msg, df, citation
	if intent == "average" and state and crop and years:
		s = min(years); e = max(years)
		sql = (
			"SELECT AVG(r.annual_rainfall) as avg_rainfall, AVG(c.c2_cost) as avg_c2 FROM rainfall_state_year r "
			"JOIN crop_cost_c2 c ON r.state=c.state AND r.year=c.year AND c.crop=? "
			"WHERE r.state=? AND r.year BETWEEN ? AND ?"
		)
		log_query(conn, question, parsed, sql)
		df = run_sql(conn, sql, (crop, state, s, e))
		msg = f"Average rainfall and C2 for {crop} in {state} during {s}-{e}"
		return msg, df, citation
	if intent == "correlation" and state and crop and years:
		s = min(years); e = max(years)
		sql = (
			"SELECT r.year, r.annual_rainfall, c.c2_cost FROM rainfall_state_year r "
			"JOIN crop_cost_c2 c ON r.state=c.state AND r.year=c.year AND c.crop=? "
			"WHERE r.state=? AND r.year BETWEEN ? AND ? ORDER BY r.year"
		)
		log_query(conn, question, parsed, sql)
		df = run_sql(conn, sql, (crop, state, s, e))
		if len(df) >= 2:
			corr = df[["annual_rainfall", "c2_cost"]].corr().iloc[0,1]
			msg = f"Correlation between rainfall and {crop} C2 in {state} ({s}-{e}): {corr:.3f}"
			return msg, df, citation
		else:
			return "Not enough data points for correlation.", df, citation
	# Fallback lookup
	if state and crop and years:
		sql = (
			"SELECT r.year, r.annual_rainfall, c.c2_cost FROM rainfall_state_year r "
			"JOIN crop_cost_c2 c ON r.state=c.state AND r.year=c.year AND c.crop=? "
			"WHERE r.state=? AND r.year IN (%s) ORDER BY r.year" % (",".join(["?"]*len(years)))
		)
		log_query(conn, question, parsed, sql)
		df = run_sql(conn, sql, (crop, state, *years))
		msg = f"Values for {crop} and rainfall in {state}"
		return msg, df, citation
	return "Please specify a state, crop, and optionally a year range.", None, citation


def main():
	st.set_page_config(page_title="Project Samarth", layout="wide")
	st.title("Project Samarth – Agriculture and Climate Q&A")

	conn = get_connection()
	ensure_schema(conn)

	st.sidebar.header("Data Loading")
	if st.sidebar.button("Load/Refresh Rainfall"):
		from data_ingestion.load_rainfall import load_and_store as load_rain
		src_id, n = load_rain()
		st.sidebar.success(f"Rainfall loaded: {n} rows (source {src_id})")
	if st.sidebar.button("Load/Refresh Costs"):
		from data_ingestion.load_costs import load_and_store as load_costs
		src_id, n = load_costs()
		st.sidebar.success(f"Costs loaded: {n} rows (source {src_id})")

	question = st.text_input("Ask a question", placeholder="e.g., What's the trend between rainfall and cotton C2 in Maharashtra 2013-2018?")
	if question:
		parsed = parse_question(question)
		msg, df, citation = answer_query(conn, question, parsed)
		st.markdown(f"**{msg}**")
		st.caption("Sources: IMD (1901-2017); MoAFW (2013-18)")
		st.code(json.dumps(parsed, indent=2))
		if df is not None and not df.empty:
			st.dataframe(df)
			if set(["year", "annual_rainfall", "c2_cost"]).issubset(df.columns):
				fig = px.line(df, x="year", y=["annual_rainfall", "c2_cost"], markers=True)
				st.plotly_chart(fig, use_container_width=True)

if __name__ == "__main__":
	main()
