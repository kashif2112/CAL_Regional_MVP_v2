from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel, Field, conint


Score = conint(ge=1, le=5)


class InputSample(BaseModel):
	question: str
	answer: str
	ground_truth: str = Field(alias="groundTruth")

	class Config:
		populate_by_name = True


class SingleEvaluationResult(BaseModel):
	question: str
	answer: str
	ground_truth: str
	correctness: Score
	completeness: Score
	relevance: Score
	reasoning: str

	@property
	def average(self) -> float:
		return round((int(self.correctness) + int(self.completeness) + int(self.relevance)) / 3.0, 2)


class AggregateReport(BaseModel):
	results: List[SingleEvaluationResult]
	avg_correctness: float
	avg_completeness: float
	avg_relevance: float
	overall_average: float
	failure_modes: Optional[List[str]] = None


