from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def run(command: list[str]) -> None:
    print(f"\n$ {' '.join(command)}", flush=True)
    env = os.environ.copy()
    env["DBT_PROFILES_DIR"] = str(ROOT)
    subprocess.run(command, cwd=ROOT, env=env, check=True)


def main() -> None:
    run([sys.executable, "scripts/generate_source_extracts.py"])
    dbt = [sys.executable, "-m", "dbt.cli.main"]
    run([*dbt, "debug", "--profiles-dir", "."])
    run([*dbt, "seed", "--profiles-dir", ".", "--full-refresh"])
    run([*dbt, "run", "--profiles-dir", "."])
    run([*dbt, "test", "--profiles-dir", "."])
    run([sys.executable, "scripts/check_pipeline_outputs.py"])


if __name__ == "__main__":
    main()
