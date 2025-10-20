from __future__ import annotations
from collections import Counter
from typing import Iterable, List

from .llm_client import LLMClient
from .prompts import JUDGE_SYSTEM_PROMPT, build_user_prompt
from .schemas import AggregateReport, InputSample, SingleEvaluationResult



class JudgeEvaluator:
	def __init__(self, client: LLMClient) -> None:
		self.client = client

	def evaluate_one(self, sample: InputSample) -> SingleEvaluationResult:
		user_prompt = build_user_prompt(sample.question, sample.answer, sample.ground_truth)
		messages = [
			{"role": "system", "content": JUDGE_SYSTEM_PROMPT},
			{"role": "user", "content": user_prompt},
		]
		obj = self.client.generate_json(messages)
		try:
			c = int(obj.get("correctness"))
			comp = int(obj.get("completeness"))
			rel = int(obj.get("relevance"))
			reason = str(obj.get("reasoning", ""))
		except Exception as exc:
			raise RuntimeError(f"Invalid JSON fields from LLM: {obj}") from exc

		return SingleEvaluationResult(
			question=sample.question,
			answer=sample.answer,
			ground_truth=sample.ground_truth,
			correctness=max(1, min(5, c)),
			completeness=max(1, min(5, comp)),
			relevance=max(1, min(5, rel)),
			reasoning=reason[:400],
		)

	def evaluate(self, samples: Iterable[InputSample]) -> AggregateReport:
		results: List[SingleEvaluationResult] = [self.evaluate_one(s) for s in samples]
		if not results:
			raise ValueError("No samples provided")
		avg_c = round(sum(r.correctness for r in results) / len(results), 2)
		avg_comp = round(sum(r.completeness for r in results) / len(results), 2)
		avg_rel = round(sum(r.relevance for r in results) / len(results), 2)
		overall = round((avg_c + avg_comp + avg_rel) / 3.0, 2)

		failures: List[str] = []
		for r in results:
			if r.correctness <= 2:
				failures.append("low_correctness")
			if r.completeness <= 2:
				failures.append("low_completeness")
			if r.relevance <= 2:
				failures.append("low_relevance")

		# Summarize failure modes by descending frequency
		counts = Counter(failures)
		ordered = [f"{k}:{v}" for k, v in counts.most_common()]

		return AggregateReport(
			results=results,
			avg_correctness=avg_c,
			avg_completeness=avg_comp,
			avg_relevance=avg_rel,
			overall_average=overall,
			failure_modes=ordered,
		)


