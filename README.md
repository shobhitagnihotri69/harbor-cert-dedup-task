# Harbor RL Environment Task: Certificate Deduplication on VM Restart

A minimal, verified **Harbor / Terminal-Bench-3** style coding-agent task inspired by a real merged fix in [`superradcompany/microsandbox#2147`](https://github.com/superradcompany/microsandbox/pull/2147).

## The Bug
Comparing an entire PEM certificate bundle as a single string causes duplicates on every VM restart when boot order changes (`284 → 568` on a full shuffled restart; `284 → 447` on a `163`-cert shuffled subset).

## Structure
- `instruction.md` — concise task prompt (no solution leaks)
- `task.toml` — Harbor task metadata
- `environment/Dockerfile` — reproducible Python 3.12 container
- `environment/app/cert_sync.py` — pre-fix buggy implementation
- `solution/solve.sh` — reference fix (per-certificate PEM deduplication)
- `tests/test_outputs.py` — deterministic, anti-cheat pytest verifier
- `verify_locally.py` — runs all 4 trustworthiness checks without Docker

## Run Verification Locally
```bash
python3 verify_locally.py
```

### Verified Output (`verification_output.json`)
| Check | Expected | Observed |
| :--- | ---: | :--- |
| No-op (buggy starter) | `0.0` | `0.0` (`5 failed in 0.10s`) |
| Cheat (return `""`) | `0.0` | `0.0` (`5 failed in 0.08s`) |
| Cheat (ignore `incoming_certs`) | `0.0` | `0.0` (`2 failed, 3 passed in 0.04s`) |
| Gold (`solution/solve.sh`, 3 repeats) | `[1.0, 1.0, 1.0]` | **`[1.0, 1.0, 1.0]`** (`5 passed in 0.01s`) |

Uses synthetic fake PEM blocks only (no real certificates or keys).
