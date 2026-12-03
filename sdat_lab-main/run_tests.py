"""Run one stage's pytest suite and save a unique session log."""

from datetime import datetime
from pathlib import Path
import subprocess
import sys


PROJECT_DIR = Path(__file__).resolve().parent
STAGES = ("stage_one", "stage_two", "stage_three")


def create_log_path(stage: str, started_at: datetime) -> Path:
    log_dir = PROJECT_DIR / "test_logs"
    log_dir.mkdir(parents=True, exist_ok=True)

    timestamp = started_at.strftime("%Y%m%d_%H%M%S_%f")
    suffix = 0
    while True:
        extra = f"_{suffix}" if suffix else ""
        log_path = log_dir / f"{stage}_{timestamp}{extra}.log"
        try:
            log_path.open("x", encoding="utf-8").close()
        except FileExistsError:
            suffix += 1
        else:
            return log_path


def main() -> int:
    if len(sys.argv) != 2 or sys.argv[1] not in STAGES:
        stages = ", ".join(STAGES)
        print(f"Usage: python run_tests.py <{stages}>", file=sys.stderr)
        return 2

    stage = sys.argv[1]
    started_at = datetime.now()
    log_path = create_log_path(stage, started_at)
    command = [sys.executable, "-m", "pytest", "-v", "tests"]
    result = subprocess.run(
        command,
        cwd=PROJECT_DIR / stage,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )

    log_contents = (
        f"Stage: {stage}\n"
        f"Started: {started_at.isoformat(timespec='seconds')}\n"
        f"Command: {' '.join(command)}\n\n"
        f"{result.stdout}"
        f"\nTest runner exit code: {result.returncode}\n"
    )
    log_path.write_text(log_contents, encoding="utf-8")
    sys.stdout.write(result.stdout)
    sys.stdout.write(f"\nTest runner exit code: {result.returncode}\n")
    sys.stdout.write(f"Log saved to: {log_path}\n")
    return result.returncode


if __name__ == "__main__":
    raise SystemExit(main())
