from src.evaluator.schemas import InputSample


def test_input_sample_alias_parsing():
	obj = InputSample.model_validate({
		"question": "Q?",
		"answer": "A",
		"groundTruth": "GT"
	})
	assert obj.ground_truth == "GT"
	assert obj.question == "Q?"
	assert obj.answer == "A"


