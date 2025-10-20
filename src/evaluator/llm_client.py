from __future__ import annotations

import json
from typing import Any, Dict, List, Optional

from ..config import Settings


class LLMClient:
	def __init__(self, settings: Settings) -> None:
		self.settings = settings
		self._client = None

	def _ensure_client(self) -> None:
		if self.settings.mock_mode:
			return
		if self._client is not None:
			return
		if not self.settings.nvidia_api_key:
			raise RuntimeError("NVIDIA_API_KEY is required unless MOCK_MODE is enabled")
		# Import locally to keep optional dependency flexible
		from langchain_nvidia_ai_endpoints import ChatNVIDIA  # type: ignore

		self._client = ChatNVIDIA(
			model=self.settings.model,
			api_key=self.settings.nvidia_api_key,
			temperature=self.settings.temperature,
			top_p=self.settings.top_p,
			max_tokens=self.settings.max_tokens,
		)

	def generate_json(self, messages: List[Dict[str, str]], schema_hint: Optional[str] = None) -> Dict[str, Any]:
		"""
		Send messages to the LLM and parse a strict JSON object from the response.
		If MOCK_MODE is enabled, returns an empty dict; caller should handle mock.
		"""
		if self.settings.mock_mode:
			return {}

		self._ensure_client()
		assert self._client is not None

		# Try non-streaming first
		resp = self._client.invoke(messages)
		content = getattr(resp, "content", None)
		if content:
			try:
				return json.loads(content)
			except Exception as exc:
				raise RuntimeError(f"Failed to parse JSON from LLM: {content}") from exc

		# Fallback to streaming accumulation if empty or None
		buf = ""
		for chunk in self._client.stream(messages):
			if getattr(chunk, "additional_kwargs", None) and "reasoning_content" in chunk.additional_kwargs:
				# ignore reasoning stream; we only accumulate final content
				pass
			text = getattr(chunk, "content", "") or ""
			buf += text
		buf = buf.strip()
		if not buf:
			raise RuntimeError("Empty response from LLM (streaming fallback)")
		try:
			return json.loads(buf)
		except Exception as exc:
			raise RuntimeError(f"Failed to parse JSON from LLM (stream): {buf}") from exc


