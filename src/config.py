import os
from dataclasses import dataclass


@dataclass
class Settings:
	nvidia_api_key: str
	model: str = "openai/gpt-oss-120b"
	temperature: float = 1.0
	top_p: float = 1.0
	max_tokens: int = 4096
	mock_mode: bool = False


def load_settings() -> Settings:
	# Lazy-load dotenv if .env exists; avoid hard failure if not installed
	if os.path.exists(".env"):
		try:
			from dotenv import load_dotenv  # type: ignore
			load_dotenv(override=False)
		except Exception:
			pass

	api_key = os.getenv("NVIDIA_API_KEY", "")
	model = os.getenv("NVIDIA_MODEL", "openai/gpt-oss-120b")
	temperature = float(os.getenv("NVIDIA_TEMPERATURE", "1"))
	top_p = float(os.getenv("NVIDIA_TOP_P", "1"))
	max_tokens = int(os.getenv("NVIDIA_MAX_TOKENS", "4096"))
	mock_mode = os.getenv("MOCK_MODE", "false").lower() in {"1", "true", "yes"}

	return Settings(
		nvidia_api_key=api_key,
		model=model,
		temperature=temperature,
		top_p=top_p,
		max_tokens=max_tokens,
		mock_mode=mock_mode,
	)


