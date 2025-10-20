JUDGE_SYSTEM_PROMPT = (
	"You are an impartial evaluator for Q&A responses. "
	"Score the assistant's answer against the ground truth using ONLY the given information. "
	"Return a STRICT JSON object with keys: correctness, completeness, relevance, reasoning. "
	"correctness, completeness, relevance must be integers in [1,5]. "
	"reasoning must be a concise string (<= 80 words). No extra keys, no markdown."
)


def build_user_prompt(question: str, answer: str, ground_truth: str) -> str:
	return (
		"Question:\n" + question.strip() + "\n\n"
		"AssistantAnswer:\n" + answer.strip() + "\n\n"
		"GroundTruth:\n" + ground_truth.strip() + "\n\n"
		"Now return JSON like {\"correctness\":3,\"completeness\":4,\"relevance\":5,\"reasoning\":\"...\"}."
	)


