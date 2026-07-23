from __future__ import annotations

import pytest

from paydunya.client import PaydunyaClient


@pytest.fixture
def fake_keys() -> dict[str, str]:
    return {
        "master_key": "test-master-key-12345",
        "private_key": "test_private_abcdef67890",
        "token": "test-token-112233",
    }


@pytest.fixture
def client_test(fake_keys: dict[str, str]) -> PaydunyaClient:
    return PaydunyaClient(**fake_keys, mode="test")


@pytest.fixture
def client_live(fake_keys: dict[str, str]) -> PaydunyaClient:
    return PaydunyaClient(**fake_keys, mode="live")


@pytest.fixture
def mock_http(httpx_mock):
    return httpx_mock
