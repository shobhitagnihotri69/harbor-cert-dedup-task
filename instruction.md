# Fix Duplicate CA Certificates on VM Restart

`/app/cert_sync.py` merges incoming PEM certificates into an existing certificate bundle during VM startup.

Right now, when the VM restarts and the host emits the same certificates in a different order, the existing bundle grows with duplicates (for example, `284` certificates become `568` on a full shuffled restart, or `447` when a `163`-certificate subset is re-emitted in a new order).

## Task
Update `merge_cert_bundle(existing_bundle: str, incoming_certs: list[str]) -> str` in `/app/cert_sync.py` so that:
1. All unique certificates from both `existing_bundle` and `incoming_certs` are preserved (no certificates dropped or truncated).
2. Duplicate certificates are never appended again, regardless of ordering or leading/trailing whitespace around a PEM block.
3. Calling `merge_cert_bundle` repeatedly across multiple shuffled restarts is idempotent.
4. Genuinely new certificates are still added.
5. An empty `existing_bundle` or empty `incoming_certs` is handled cleanly.

## Constraints
- Do not modify files under `/tests/`.
- Keep the function signature unchanged.
