from __future__ import annotations

import argparse
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SCRIPTS = ROOT / "scripts"


def execute(script: str, args: list[str], *, retries: int = 0, retry_delay: float = 30.0) -> bool:
    command = [sys.executable, str(SCRIPTS / script), *args]
    for attempt in range(1, retries + 2):
        try:
            subprocess.run(command, cwd=ROOT, check=True)
            return True
        except subprocess.CalledProcessError as exc:
            if attempt <= retries:
                print(
                    f"[run.py] {script} failed (attempt {attempt}/{retries + 1}), "
                    f"retrying in {retry_delay:.0f}s...",
                    file=sys.stderr,
                )
                time.sleep(retry_delay)
            else:
                print(
                    f"[run.py] {script} failed after {attempt} attempt(s) "
                    f"with exit code {exc.returncode}",
                    file=sys.stderr,
                )
                return False
    return False


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Skill Harvester command runner")
    parser.add_argument(
        "command",
        choices=["collect", "analyze", "consolidate", "audit", "build-readme", "all"],
    )
    parser.add_argument("--limit", type=int, default=None)
    parser.add_argument("--retries", type=int, default=3)
    parser.add_argument("--retry-delay", type=float, default=30.0)
    args = parser.parse_args()

    optional_limit = ["--limit", str(args.limit)] if args.limit else []
    retry_kwargs = {"retries": args.retries, "retry_delay": args.retry_delay}

    if args.command == "collect":
        ok = execute("collect_skills.py", optional_limit, **retry_kwargs)
    elif args.command == "analyze":
        ok = execute("analyze_skills.py", optional_limit, **retry_kwargs)
    elif args.command == "consolidate":
        ok = execute("consolidate_skills.py", optional_limit, **retry_kwargs)
    elif args.command == "audit":
        ok = execute("audit_library.py", [])
    elif args.command == "build-readme":
        ok = execute("build_readme.py", [])
    else:  # all
        ok = execute("collect_skills.py", optional_limit, **retry_kwargs)
        if ok:
            ok = execute("analyze_skills.py", optional_limit, **retry_kwargs)
        if ok:
            ok = execute("consolidate_skills.py", optional_limit, **retry_kwargs)
        if ok:
            ok = execute("build_readme.py", [])
        else:
            print("[run.py] Skipping remaining steps because an earlier step failed.", file=sys.stderr)

    sys.exit(0 if ok else 1)
