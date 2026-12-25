#!/usr/bin/env bash
set -euo pipefail

TARGET="${CERT_SYNC_PATH:-/app/cert_sync.py}"

cat <<'EOF' > "$TARGET"
"""Certificate bundle merge helper (reference fix)."""

import re

CERT_BLOCK_RE = re.compile(
    r"-----BEGIN CERTIFICATE-----.*?-----END CERTIFICATE-----",
    re.DOTALL,
)


def merge_cert_bundle(existing_bundle: str, incoming_certs: list[str]) -> str:
    """Merge incoming PEM certificate blocks into existing_bundle without duplicates."""
    seen: set[str] = set()
    merged: list[str] = []

    candidates = CERT_BLOCK_RE.findall(existing_bundle or "")
    for item in incoming_certs or []:
        blocks = CERT_BLOCK_RE.findall(item)
        candidates.extend(blocks if blocks else ([item] if item.strip() else []))

    for block in candidates:
        norm = block.strip()
        if norm and norm not in seen:
            seen.add(norm)
            merged.append(norm)

    return ("\n".join(merged) + "\n") if merged else ""
EOF
