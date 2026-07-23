from __future__ import annotations

import hashlib

from paydunya.ipn import verify_ipn_hash


def test_verify_valid_hash():
    master_key = "my-super-secret-master-key"
    expected = hashlib.sha512(master_key.encode()).hexdigest()
    assert verify_ipn_hash(master_key, expected) is True


def test_verify_invalid_hash():
    master_key = "my-super-secret-master-key"
    assert verify_ipn_hash(master_key, "definitely-not-the-right-hash") is False


def test_different_keys_produce_different_hashes():
    key_a = "key-alpha"
    key_b = "key-beta"
    hash_a = hashlib.sha512(key_a.encode()).hexdigest()
    hash_b = hashlib.sha512(key_b.encode()).hexdigest()

    assert hash_a != hash_b
    assert verify_ipn_hash(key_a, hash_a) is True
    assert verify_ipn_hash(key_a, hash_b) is False


def test_empty_key():
    empty_hash = hashlib.sha512(b"").hexdigest()
    assert verify_ipn_hash("", empty_hash) is True
    assert verify_ipn_hash("", "not-empty-hash") is False
