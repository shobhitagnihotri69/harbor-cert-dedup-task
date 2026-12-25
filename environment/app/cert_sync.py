"""Certificate bundle merge helper (pre-fix buggy version).

Inspired by the restart duplication bug fixed in superradcompany/microsandbox#2147.
"""

import re

CERT_BLOCK_RE = re.compile(
    r"-----BEGIN CERTIFICATE-----.*?-----END CERTIFICATE-----",
    re.DOTALL,
)


def merge_cert_bundle(existing_bundle: str, incoming_certs: list[str]) -> str:
    """Merge incoming PEM certificate blocks into existing_bundle.

    BUG: Compares the entire concatenated bundle string, so shuffled boot order
    causes duplicate certificates to be appended on every restart.
    """
    incoming_bundle = "\n".join(incoming_certs)
    if existing_bundle.strip() == incoming_bundle.strip():
        return existing_bundle
    if not existing_bundle.strip():
        return incoming_bundle + ("\n" if incoming_bundle else "")
    return existing_bundle.rstrip() + "\n" + incoming_bundle + "\n"
