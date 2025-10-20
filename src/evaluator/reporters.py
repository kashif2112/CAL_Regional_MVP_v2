from __future__ import annotations

import csv
from pathlib import Path
from typing import Iterable

from .schemas import AggregateReport, SingleEvaluationResult


def write_csv(report: AggregateReport, out_path: Path) -> None:
	out_path.parent.mkdir(parents=True, exist_ok=True)
	with out_path.open("w", encoding="utf-8", newline="") as f:
		writer = csv.writer(f)
		writer.writerow([
			"question",
			"answer",
			"ground_truth",
			"correctness",
			"completeness",
			"relevance",
			"average",
		])
		for r in report.results:
			writer.writerow([
				r.question,
				r.answer,
				r.ground_truth,
				int(r.correctness),
				int(r.completeness),
				int(r.relevance),
				r.average,
			])
		# footer summary row
		writer.writerow([])
		writer.writerow(["avg_correctness", report.avg_correctness])
		writer.writerow(["avg_completeness", report.avg_completeness])
		writer.writerow(["avg_relevance", report.avg_relevance])
		writer.writerow(["overall_average", report.overall_average])
		if report.failure_modes:
			writer.writerow(["failure_modes", ", ".join(report.failure_modes)])


def write_html(report: AggregateReport, out_path: Path) -> None:
	out_path.parent.mkdir(parents=True, exist_ok=True)
	head = (
		"<!DOCTYPE html><html lang=\"en\"><head><meta charset=\"utf-8\">"
		"<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">"
		"<title>LLM Judge Report</title>"
		"<style>body{font-family:Segoe UI,Arial,sans-serif;margin:24px}"
		"table{border-collapse:collapse;width:100%}th,td{border:1px solid #ddd;padding:8px;vertical-align:top}"
		"th{background:#f5f5f5;text-align:left}code{white-space:pre-wrap}"
		".kpi{display:flex;gap:16px;margin:12px 0} .kpi div{background:#f5f7ff;border:1px solid #dfe3f8;padding:8px 12px;border-radius:8px}"
		".pill{display:inline-block;background:#eef7ee;border:1px solid #cde5cd;padding:2px 8px;border-radius:999px;margin-right:6px}"
		"</style></head><body>"
	)
	summary = (
		f"<h2>LLM as a Judge - Report</h2>"
		f"<div class=\"kpi\">"
		f"<div>Avg Correctness: <b>{report.avg_correctness}</b></div>"
		f"<div>Avg Completeness: <b>{report.avg_completeness}</b></div>"
		f"<div>Avg Relevance: <b>{report.avg_relevance}</b></div>"
		f"<div>Overall: <b>{report.overall_average}</b></div>"
		f"</div>"
	)
	fm = ""
	if report.failure_modes:
		pills = "".join(f"<span class=\"pill\">{m}</span>" for m in report.failure_modes)
		fm = f"<div>Failure modes: {pills}</div>"

	rows = []
	for r in report.results:
		rows.append(
			"<tr>"
			f"<td><code>{html_escape(r.question)}</code></td>"
			f"<td><code>{html_escape(r.answer)}</code></td>"
			f"<td><code>{html_escape(r.ground_truth)}</code></td>"
			f"<td>{int(r.correctness)}</td>"
			f"<td>{int(r.completeness)}</td>"
			f"<td>{int(r.relevance)}</td>"
			f"<td>{r.average}</td>"
			"</tr>"
		)

	table = (
		"<table><thead><tr>"
		"<th>Question</th><th>Answer</th><th>Ground Truth</th>"
		"<th>Correctness</th><th>Completeness</th><th>Relevance</th><th>Average</th>"
		"</tr></thead><tbody>" + "".join(rows) + "</tbody></table>"
	)
	foot = "</body></html>"

	html = head + summary + fm + table + foot
	out_path.write_text(html, encoding="utf-8")


def html_escape(text: str) -> str:
	return (
		text.replace("&", "&amp;")
		.replace("<", "&lt;")
		.replace(">", "&gt;")
	)


