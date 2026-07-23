from __future__ import annotations

from typing import Any

import httpx

from paydunya.exceptions import APIError
from paydunya.exceptions import AuthenticationError
from paydunya.exceptions import PaydunyaError

TEST_BASE = "https://app.paydunya.com/sandbox-api/v1"
LIVE_BASE = "https://app.paydunya.com/api/v1"
DMP_BASE = "https://app.paydunya.com/api/v1"


class PaydunyaClient:
    def __init__(
        self,
        master_key: str,
        private_key: str,
        token: str,
        *,
        mode: str = "live",
        timeout: float = 30.0,
        transport: httpx.BaseTransport | None = None,
    ) -> None:
        if mode not in ("test", "live"):
            raise ValueError("mode must be 'test' or 'live'")

        self.master_key = master_key
        self.private_key = private_key
        self.token = token
        self.mode = mode
        self.timeout = timeout

        self._headers = {
            "PAYDUNYA-MASTER-KEY": master_key,
            "PAYDUNYA-PRIVATE-KEY": private_key,
            "PAYDUNYA-TOKEN": token,
            "Content-Type": "application/json",
            "User-Agent": "paydunya-python/2.0",
        }

        self._transport = transport or httpx.HTTPTransport()
        self._http = httpx.Client(
            base_url=LIVE_BASE,
            headers=self._headers,
            timeout=httpx.Timeout(timeout),
            transport=self._transport,
        )

    def _resolve_url(self, path: str, use_sandbox: bool = False) -> str:
        base = TEST_BASE if use_sandbox else LIVE_BASE
        return f"{base}/{path.lstrip('/')}"

    def _handle_response(self, response: httpx.Response) -> dict[str, Any]:
        if response.status_code != 200:
            raise PaydunyaError(f"HTTP {response.status_code}: {response.text}")

        try:
            data: dict[str, Any] = response.json()
        except ValueError:
            return {"raw": response.text}

        response_code = data.get("response_code") or data.get("response-code")

        if response_code is not None and response_code != "00":
            message = data.get("response_text", data.get("message", "Unknown error"))
            if response_code in ("1000", "4000"):
                raise AuthenticationError(response_code, message)
            raise APIError(response_code, message)

        return data

    def _send(self, method: str, path: str, json: dict[str, Any] | None = None) -> dict[str, Any]:
        use_sandbox = self.mode == "test" and "dmp" not in path
        url = self._resolve_url(path, use_sandbox=use_sandbox)
        try:
            response = self._http.request(method, url, json=json)
        except httpx.RequestError as exc:
            raise PaydunyaError(f"HTTP request failed: {exc}") from exc
        return self._handle_response(response)

    def post(self, path: str, data: dict[str, Any] | None = None) -> dict[str, Any]:
        return self._send("POST", path, json=data)

    def get(self, path: str) -> dict[str, Any]:
        return self._send("GET", path)

    def dmp_post(self, path: str, data: dict[str, Any] | None = None) -> dict[str, Any]:
        url = f"{DMP_BASE}/{path.lstrip('/')}"
        try:
            response = self._http.post(url, json=data)
        except httpx.RequestError as exc:
            raise PaydunyaError(f"HTTP request failed: {exc}") from exc
        return self._handle_response(response)

    def close(self) -> None:
        self._http.close()
