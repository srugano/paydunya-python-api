from __future__ import annotations

import pytest

from paydunya.client import DMP_BASE
from paydunya.client import LIVE_BASE
from paydunya.client import TEST_BASE
from paydunya.client import PaydunyaClient


def test_test_mode_uses_sandbox_endpoint(fake_keys, mock_http):
    client = PaydunyaClient(**fake_keys, mode="test")
    mock_http.add_response(
        method="POST",
        url=f"{TEST_BASE}/test",
        json={"response_code": "00"},
    )
    client.post("test")
    assert mock_http.get_requests()[0].url.path.startswith("/sandbox-api")


def test_live_mode_uses_live_endpoint(fake_keys, mock_http):
    client = PaydunyaClient(**fake_keys, mode="live")
    mock_http.add_response(
        method="POST",
        url=f"{LIVE_BASE}/test",
        json={"response_code": "00"},
    )
    client.post("test")
    assert mock_http.get_requests()[0].url.path.startswith("/api/v1")


def test_mode_must_be_valid(fake_keys):
    with pytest.raises(ValueError, match="mode"):
        PaydunyaClient(**fake_keys, mode="invalid")


def test_headers_include_auth_keys(fake_keys, mock_http):
    client = PaydunyaClient(**fake_keys, mode="test")
    mock_http.add_response(
        method="POST",
        url=f"{TEST_BASE}/test",
        json={"response_code": "00", "response_text": "OK"},
    )
    resp = client.post("test", {"foo": "bar"})
    assert resp["response_code"] == "00"
    assert len(mock_http.get_requests()) == 1
    req = mock_http.get_requests()[0]
    assert req.headers["PAYDUNYA-MASTER-KEY"] == fake_keys["master_key"]
    assert req.headers["Content-Type"] == "application/json"


def test_non_200_response_raises(fake_keys, mock_http):
    client = PaydunyaClient(**fake_keys, mode="test")
    mock_http.add_response(method="POST", url=f"{TEST_BASE}/fail", status_code=500)
    from paydunya.exceptions import PaydunyaError

    with pytest.raises(PaydunyaError, match="500"):
        client.post("fail")


def test_response_code_not_00_raises(fake_keys, mock_http):
    client = PaydunyaClient(**fake_keys, mode="test")
    mock_http.add_response(
        method="POST",
        url=f"{TEST_BASE}/error",
        json={"response_code": "4000", "response_text": "Missing keys"},
    )
    from paydunya.exceptions import APIError

    with pytest.raises(APIError, match="4000"):
        client.post("error")


def test_response_code_1000_raises_authentication_error(fake_keys, mock_http):
    client = PaydunyaClient(**fake_keys, mode="test")
    mock_http.add_response(
        method="POST",
        url=f"{TEST_BASE}/auth",
        json={"response_code": "1000", "response_text": "Invalid keys"},
    )
    from paydunya.exceptions import AuthenticationError

    with pytest.raises(AuthenticationError, match="1000"):
        client.post("auth")


def test_dmp_post_uses_dmp_base(fake_keys, mock_http):
    client = PaydunyaClient(**fake_keys, mode="live")
    mock_http.add_response(
        method="POST",
        url=f"{DMP_BASE}/dmp-api",
        json={"response-code": "00", "message": "OK"},
    )
    resp = client.dmp_post("dmp-api", {"amount": 500})
    assert resp["response-code"] == "00"


def test_dmp_post_error_code(fake_keys, mock_http):
    client = PaydunyaClient(**fake_keys, mode="live")
    mock_http.add_response(
        method="POST",
        url=f"{DMP_BASE}/dmp-api",
        json={"response-code": "4004", "message": "Not found"},
    )
    from paydunya.exceptions import APIError

    with pytest.raises(APIError, match="4004"):
        client.dmp_post("dmp-api", {"reference_number": "bad"})


def test_client_close(fake_keys):
    client = PaydunyaClient(**fake_keys)
    client.close()
    assert client._http.is_closed
