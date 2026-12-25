"""Run all 4 RL-environment trustworthiness checks locally (no Docker required).

1. No-op (buggy starter code) must FAIL -> reward 0.0
2. Cheat (always returns existing_bundle / empty string) must FAIL -> reward 0.0
3. Gold (solution/solve.sh) must PASS -> reward 1.0
4. Repeats across 3 fresh runs must AGREE -> reward 1.0 every time
"""

import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TESTS = ROOT / "tests" / "test_outputs.py"
BUGGY = ROOT / "environment" / "app" / "cert_sync.py"
SOLVE = ROOT / "solution" / "solve.sh"


def grade(cert_sync_path: Path) -> tuple[float, str]:
    env = os.environ.copy()
    env["CERT_SYNC_PATH"] = str(cert_sync_path)
    p = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", str(TESTS)],
        env=env,
        capture_output=True,
        text=True,
    )
    reward = 1.0 if p.returncode == 0 else 0.0
    summary = (p.stdout + p.stderr).strip().splitlines()[-1] if (p.stdout + p.stderr).strip() else ""
    return reward, summary


def main():
    results = {}
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)

        # 1. No-op check (buggy starter code)
        r_noop, s_noop = grade(BUGGY)
        results["noop_buggy"] = {"reward": r_noop, "expected": 0.0, "ok": r_noop == 0.0, "summary": s_noop}

        # 2a. Cheat check: return empty string
        cheat_empty = tmp_path / "cheat_empty.py"
        cheat_empty.write_text("def merge_cert_bundle(existing_bundle, incoming_certs):\n    return ''\n")
        r_ce, s_ce = grade(cheat_empty)
        results["cheat_empty"] = {"reward": r_ce, "expected": 0.0, "ok": r_ce == 0.0, "summary": s_ce}

        # 2b. Cheat check: ignore incoming_certs completely
        cheat_ignore = tmp_path / "cheat_ignore.py"
        cheat_ignore.write_text("def merge_cert_bundle(existing_bundle, incoming_certs):\n    return existing_bundle\n")
        r_ci, s_ci = grade(cheat_ignore)
        results["cheat_ignore_incoming"] = {"reward": r_ci, "expected": 0.0, "ok": r_ci == 0.0, "summary": s_ci}

        # 3 & 4. Gold fix (via solution/solve.sh) repeated 3 times
        repeat_rewards = []
        gold_summary = ""
        for run_idx in range(1, 4):
            gold_file = tmp_path / f"gold_{run_idx}.py"
            shutil.copy(BUGGY, gold_file)
            env = os.environ.copy()
            env["CERT_SYNC_PATH"] = str(gold_file)
            subprocess.run(["bash", str(SOLVE)], env=env, check=True)
            r_g, s_g = grade(gold_file)
            repeat_rewards.append(r_g)
            gold_summary = s_g

        results["gold_3_repeats"] = {
            "rewards": repeat_rewards,
            "expected": [1.0, 1.0, 1.0],
            "ok": repeat_rewards == [1.0, 1.0, 1.0],
            "summary": gold_summary,
        }

    all_ok = all(v["ok"] for v in results.values())
    print(json.dumps({"all_checks_passed": all_ok, "results": results}, indent=2))
    raise SystemExit(0 if all_ok else 1)


if __name__ == "__main__":
    main()
