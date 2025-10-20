import json
import os
import subprocess
import sys
from pathlib import Path


def test_cli_mock_run(tmp_path: Path):
	proj = Path.cwd()
	data = proj / "data" / "samples.json"
	out = tmp_path / "report.json"
	env = os.environ.copy()
	env["MOCK_MODE"] = "true"
	cmd = [sys.executable, "-m", "src.cli", str(data), "--out", str(out)]
	res = subprocess.run(cmd, cwd=proj, env=env, capture_output=True, text=True)
	assert res.returncode == 0, res.stderr
	assert out.exists()
	obj = json.loads(out.read_text())
	assert "results" in obj and len(obj["results"]) >= 1


