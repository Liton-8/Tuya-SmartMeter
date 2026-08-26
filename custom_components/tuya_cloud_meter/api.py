"""Minimal asynchronous Tuya Cloud OpenAPI client."""

from __future__ import annotations

import hashlib
import hmac
import json
from time import monotonic, time
from typing import Any
from urllib.parse import urlencode

from aiohttp import ClientError, ClientSession, ClientTimeout


class TuyaCloudError(Exception):
    """Base exception for Tuya Cloud failures."""


class TuyaCloudAuthError(TuyaCloudError):
    """Raised for invalid or unauthorized credentials."""


class TuyaCloudConnectionError(TuyaCloudError):
    """Raised when Tuya Cloud cannot be reached."""


class TuyaCloudApiError(TuyaCloudError):
    """Raised when Tuya Cloud returns an API error."""

    def __init__(self, code: Any, message: str) -> None:
        super().__init__(f"Tuya API error {code}: {message}")
        self.code = code


class TuyaCloudClient:
    """Read-only client for the Tuya Cloud device-status API."""

    def __init__(
        self,
        session: ClientSession,
        endpoint: str,
        client_id: str,
        client_secret: str,
        device_id: str,
    ) -> None:
        self._session = session
        self._endpoint = endpoint.rstrip("/")
        self._client_id = client_id
        self._client_secret = client_secret.encode()
        self._device_id = device_id
        self._access_token: str | None = None
        self._token_expires_at = 0.0

    @staticmethod
    def _string_to_sign(method: str, path_with_query: str, body: bytes = b"") -> str:
        body_hash = hashlib.sha256(body).hexdigest()
        return f"{method.upper()}\n{body_hash}\n\n{path_with_query}"

    def _headers(
        self,
        method: str,
        path_with_query: str,
        access_token: str | None = None,
        body: bytes = b"",
    ) -> dict[str, str]:
        timestamp = str(int(time() * 1000))
        string_to_sign = self._string_to_sign(method, path_with_query, body)
        sign_source = (
            self._client_id + (access_token or "") + timestamp + string_to_sign
        )
        signature = (
            hmac.new(self._client_secret, sign_source.encode(), hashlib.sha256)
            .hexdigest()
            .upper()
        )

        headers = {
            "client_id": self._client_id,
            "sign": signature,
            "sign_method": "HMAC-SHA256",
            "t": timestamp,
            "lang": "en",
        }
        if access_token:
            headers["access_token"] = access_token
        return headers

    async def _request(
        self,
        method: str,
        path: str,
        *,
        query: dict[str, Any] | None = None,
        access_token: str | None = None,
    ) -> Any:
        path_with_query = path
        if query:
            path_with_query += "?" + urlencode(sorted(query.items()))

        headers = self._headers(method, path_with_query, access_token)
        try:
            async with self._session.request(
                method,
                self._endpoint + path_with_query,
                headers=headers,
                timeout=ClientTimeout(total=15),
            ) as response:
                response.raise_for_status()
                payload = await response.json(content_type=None)
        except (ClientError, TimeoutError, json.JSONDecodeError) as err:
            raise TuyaCloudConnectionError("Unable to contact Tuya Cloud") from err

        if not isinstance(payload, dict):
            raise TuyaCloudApiError("invalid_response", "Response is not an object")
        if not payload.get("success", False):
            code = payload.get("code", "unknown")
            message = str(payload.get("msg", "Unknown error"))
            if str(code) in {"1001", "1002", "1004", "1005", "1010", "1011"}:
                raise TuyaCloudAuthError(f"Tuya authentication failed ({code})")
            raise TuyaCloudApiError(code, message)
        return payload.get("result")

    async def _async_token(self, *, force: bool = False) -> str:
        if not force and self._access_token and monotonic() < self._token_expires_at:
            return self._access_token

        result = await self._request("GET", "/v1.0/token", query={"grant_type": 1})
        if not isinstance(result, dict) or not result.get("access_token"):
            raise TuyaCloudAuthError("Tuya token response is incomplete")

        self._access_token = str(result["access_token"])
        expire_time = max(120, int(result.get("expire_time", 7200)))
        self._token_expires_at = monotonic() + expire_time - 60
        return self._access_token

    async def async_get_status(self) -> list[dict[str, Any]]:
        """Return the current cloud status of the configured device."""
        token = await self._async_token()
        paths = (
            f"/v2.0/cloud/thing/{self._device_id}/shadow/properties",
            f"/v1.0/iot-03/devices/{self._device_id}/status",
            f"/v1.0/devices/{self._device_id}/status",
        )
        last_error: TuyaCloudApiError | None = None
        for path in paths:
            try:
                result = await self._request("GET", path, access_token=token)
            except TuyaCloudAuthError:
                token = await self._async_token(force=True)
                result = await self._request("GET", path, access_token=token)
            except TuyaCloudApiError as err:
                # Projects differ in the API permission packages they expose.
                # Try the standard and legacy status routes after the preferred
                # thing-shadow route.
                last_error = err
                continue

            if isinstance(result, dict) and isinstance(result.get("properties"), list):
                return result["properties"]
            if isinstance(result, list):
                return result
            last_error = TuyaCloudApiError(
                "invalid_status", "Device status has an unsupported structure"
            )

        if last_error:
            raise last_error
        raise TuyaCloudApiError("invalid_status", "No device status was returned")
