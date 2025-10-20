from src.config import Settings
from src.evaluator.judge import JudgeEvaluator
from src.evaluator.llm_client import LLMClient
from src.evaluator.schemas import InputSample


def test_judge_mock_scoring():
	settings = Settings(nvidia_api_key="", mock_mode=True)
	client = LLMClient(settings)
	evalr = JudgeEvaluator(client)

	sample = InputSample.model_validate({
		"question": "What is capital of France?",
		"answer": "Paris is capital of France.",
		"groundTruth": "Paris is the capital of France."
	})
	report = evalr.evaluate([sample])
	assert report.results[0].correctness >= 3
	assert report.overall_average >= 3


