"""Deterministic verifier for harbor-cert-dedup-task (anti-cheat safe)."""

import importlib.util
import os
import random
import re

CERT_BLOCK_RE = re.compile(
    r"-----BEGIN CERTIFICATE-----.*?-----END CERTIFICATE-----",
    re.DOTALL,
)


def _load_module():
    path = os.environ.get("CERT_SYNC_PATH", "/app/cert_sync.py")
    spec = importlib.util.spec_from_file_location("cert_sync", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _make_fake_cert(idx: int) -> str:
    return (
        "-----BEGIN CERTIFICATE-----\n"
        f"SYNTHETICCERT{idx:04d}NOTAREALKEY\n"
        "-----END CERTIFICATE-----"
    )


def _extract(bundle: str) -> list[str]:
    return [b.strip() for b in CERT_BLOCK_RE.findall(bundle)]


def test_shuffled_full_restart_preserves_unique_set():
    mod = _load_module()
    base = [_make_fake_cert(i) for i in range(284)]
    existing = "\n".join(base) + "\n"
    shuffled = base[:]
    random.Random(42).shuffle(shuffled)

    out = mod.merge_cert_bundle(existing, shuffled)
    blocks = _extract(out)
    assert len(blocks) == 284, f"Expected 284 certs, got {len(blocks)}"
    assert set(blocks) == set(base), "Merged bundle lost or altered certificates!"


def test_partial_shuffled_subset_no_duplication():
    mod = _load_module()
    base = [_make_fake_cert(i) for i in range(284)]
    existing = "\n".join(base) + "\n"
    subset = base[:]
    random.Random(7).shuffle(subset)
    subset = subset[:163]

    out = mod.merge_cert_bundle(existing, subset)
    blocks = _extract(out)
    assert len(blocks) == 284, f"Expected 284 certs, got {len(blocks)}"
    assert set(blocks) == set(base)


def test_multiple_restarts_idempotent_across_seeds():
    mod = _load_module()
    base = [_make_fake_cert(i) for i in range(284)]
    bundle = "\n".join(base) + "\n"
    for seed in (1, 2, 3):
        shuffled = base[:]
        random.Random(seed).shuffle(shuffled)
        bundle = mod.merge_cert_bundle(bundle, shuffled)
        blocks = _extract(bundle)
        assert len(blocks) == 284
        assert set(blocks) == set(base)


def test_new_certificate_is_added_once():
    mod = _load_module()
    base = [_make_fake_cert(i) for i in range(284)]
    new_cert = _make_fake_cert(999)
    existing = "\n".join(base) + "\n"
    incoming = [new_cert, base[10], new_cert]

    out = mod.merge_cert_bundle(existing, incoming)
    blocks = _extract(out)
    assert len(blocks) == 285
    assert set(blocks) == set(base) | {new_cert}


def test_whitespace_duplicates_and_empty_inputs():
    mod = _load_module()
    c0 = _make_fake_cert(0)
    c1 = _make_fake_cert(1)
    assert _extract(mod.merge_cert_bundle("", [])) == []
    assert _extract(mod.merge_cert_bundle("", [c0, f"\n{c0}\n", c1])) == [c0, c1]
    assert set(_extract(mod.merge_cert_bundle(f"{c0}\n", []))) == {c0}
