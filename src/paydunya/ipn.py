from __future__ import annotations

import hashlib
import hmac


def verify_ipn_hash(master_key: str, received_hash: str) -> bool:
    computed = hashlib.sha512(master_key.encode()).hexdigest()
    return hmac.compare_digest(computed, received_hash)
