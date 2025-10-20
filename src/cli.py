from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import List

from .config import load_settings
from .evaluator.judge import JudgeEvaluator
from .evaluator.llm_client import LLMClient
from .evaluator.schemas import AggregateReport, InputSample
from .evaluator.reporters import write_csv, write_html


def read_samples(path: Path) -> List[InputSample]:
	data = json.loads(path.read_text(encoding="utf-8"))
	if isinstance(data, dict) and "samples" in data:
		data = data["samples"]
	if not isinstance(data, list):
		raise ValueError("Input JSON must be a list or an object with 'samples' list")
	return [InputSample.model_validate(item) for item in data]


def write_report(report: AggregateReport, out_path: Path) -> None:
	out_path.write_text(report.model_dump_json(by_alias=True, indent=2), encoding="utf-8")


def main() -> None:
	parser = argparse.ArgumentParser(description="LLM as a Judge - evaluator CLI")
	parser.add_argument("input", type=str, help="Path to samples JSON")
	parser.add_argument("--out", type=str, default="reports/report.json", help="Output JSON path")
	parser.add_argument("--csv", type=str, default=None, help="Optional CSV output path")
	parser.add_argument("--html", type=str, default=None, help="Optional HTML output path")
	args = parser.parse_args()

	settings = load_settings()
	client = LLMClient(settings)
	evaluator = JudgeEvaluator(client)

	in_path = Path(args.input)
	out_path = Path(args.out)
	out_path.parent.mkdir(parents=True, exist_ok=True)

	samples = read_samples(in_path)
	report = evaluator.evaluate(samples)
	write_report(report, out_path)
	if args.csv:
		write_csv(report, Path(args.csv))
	if args.html:
		write_html(report, Path(args.html))

	print(f"Wrote report to {out_path}")
	if args.csv:
		print(f"Wrote CSV to {args.csv}")
	if args.html:
		print(f"Wrote HTML to {args.html}")
	print(f"Overall average: {report.overall_average}")
	if report.failure_modes:
		print("Failure modes:", ", ".join(report.failure_modes))


if __name__ == "__main__":
	main()


