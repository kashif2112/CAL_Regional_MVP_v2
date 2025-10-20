## CALRegional LLM as A Judge

A small, modular MVP that evaluates chatbot answers against ground truth using an LLM “judge.” It scores each answer on three axes — correctness, completeness, and relevance (1–5) — and returns concise reasoning plus an aggregate report.

### Highlights
- Minimal dependencies, modular structure (`src/evaluator/*`).
- Pluggable LLM client using `langchain-nvidia-ai-endpoints` `ChatNVIDIA`.
- Deterministic CLI runner with JSON, CSV, and HTML outputs.
- Mock mode for offline runs (no API calls).

### Project Structure
```
src/
  cli.py                   # CLI entrypoint
  config.py                # Env-based configuration loader
  evaluator/
    __init__.py
    llm_client.py          # ChatNVIDIA wrapper (streaming fallback + JSON parsing)
    prompts.py             # System + user prompt builders
    judge.py               # Evaluation orchestration and aggregation
    schemas.py             # Pydantic models for inputs/outputs (v2)
    reporters.py           # CSV and HTML reporters
data/
  samples.json             # Example input dataset
reports/                   # Output directory (JSON/CSV/HTML)
```

### Approach & Architecture
- Input samples contain: `question`, `answer`, and `groundTruth`.
- The evaluator prompts an LLM judge with a strict instruction to return JSON:
  - `correctness` (1–5), `completeness` (1–5), `relevance` (1–5), `reasoning` (<= ~80 words)
- Results are parsed into Pydantic models and aggregated to produce:
  - Averages per metric, overall average, and a simple failure mode summary.
- Robustness:
  - Non-streaming call first; if empty, fall back to streaming accumulation.
  - Mock mode computes heuristic scores from keyword overlap (fast, offline).

Prompting strategy (core):
- System prompt instructs strict JSON output with only required keys.
- User prompt concatenates Question, AssistantAnswer, GroundTruth and asks for the JSON schema explicitly.

### Installation
```
pip install -r requirements.txt
```

### Configuration (.env)
- `NVIDIA_API_KEY`: required for real LLM runs (omit if `MOCK_MODE=true`)
- `NVIDIA_MODEL`: default `openai/gpt-oss-120b`
- `NVIDIA_TEMPERATURE`: default `1`
- `NVIDIA_TOP_P`: default `1`
- `NVIDIA_MAX_TOKENS`: default `4096`
- `MOCK_MODE`: default `false` (set to `true` to disable API calls)

Example `.env` for real runs:
```
NVIDIA_API_KEY=nvapi-************************
NVIDIA_MODEL=openai/gpt-oss-120b
NVIDIA_TEMPERATURE=1
NVIDIA_TOP_P=1
NVIDIA_MAX_TOKENS=4096
MOCK_MODE=false
```

### Input Format
Either shape is accepted:
```
{
  "samples": [
    {"question": "...", "answer": "...", "groundTruth": "..."}
  ]
}
```
or
```
[
  {"question": "...", "answer": "...", "groundTruth": "..."}
]
```

### Running Commands
- JSON only:
```
python -m src.cli data/samples.json --out reports/report.json
```
- JSON + CSV + HTML:
```
python -m src.cli data/samples.json \
  --out reports/report.json \
  --csv reports/report.csv \
  --html reports/report.html
```
- Mock mode (no API calls): set in `.env`:
```
MOCK_MODE=true
```

### Outputs
- JSON (`reports/report.json`): machine-readable results and aggregates
- CSV (`reports/report.csv`): flat rows for spreadsheets
- HTML (`reports/report.html`): readable report with KPIs and table

### Extensibility
- Add new metrics: extend `schemas.SingleEvaluationResult`, update prompts, and aggregation.
- Alternate judge models: set `NVIDIA_MODEL` in `.env`.
- Additional outputs: add new writers in `reporters.py` and CLI flags in `cli.py`.

### Troubleshooting
- Duplicate model alias error for `openai/gpt-oss-120b`:
  - Upgrading `langchain-nvidia-ai-endpoints` or temporarily switching to a unique ID (e.g., `meta/llama-3.1-8b-instruct`) resolves it.
- Empty response from LLM:
  - The client falls back to streaming; ensure `NVIDIA_API_KEY` is valid and the model is accessible.
- Pydantic warnings:
  - Code uses v2 APIs (`model_validate`, `model_dump_json`). Warnings are safe; functionality is correct.

### Security Notes
- Never commit real API keys. Use `.env` locally.

### Timeboxing & MVP Decisions
- Limited scope: small sample set, strict JSON schema, lightweight aggregation, and simple reporters to meet the 3–4 hour MVP target.



