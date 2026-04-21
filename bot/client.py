import hashlib
import hmac
import logging
import time
from typing import Any, Optional
from urllib.parse import urlencode

import requests

from .exceptions import ApiError, ConfigError, NetworkError


class BinanceFuturesClient:
    """Minimal Binance USDT-M futures client for testnet order placement."""

    def __init__(
        self,
        api_key: str,
        api_secret: str,
        base_url: str = "https://testnet.binancefuture.com",
        recv_window: int = 5000,
        timeout: int = 10,
    ) -> None:
        if not api_key or not api_secret:
            raise ConfigError("API key and API secret are required")

        self.api_key = api_key
        self.api_secret = api_secret.encode("utf-8")
        self.base_url = base_url.rstrip("/")
        self.recv_window = recv_window
        self.timeout = timeout
        self.logger = logging.getLogger(self.__class__.__name__)

    def _sign(self, params: dict[str, Any]) -> str:
        query = urlencode(params, doseq=True)
        signature = hmac.new(
            self.api_secret,
            query.encode("utf-8"),
            hashlib.sha256,
        )
        return signature.hexdigest()

    def _request(
        self,
        method: str,
        path: str,
        params: Optional[dict[str, Any]] = None,
        signed: bool = False,
    ) -> dict[str, Any]:
        url = f"{self.base_url}{path}"
        params = params.copy() if params else {}

        if signed:
            params["timestamp"] = int(time.time() * 1000)
            params["recvWindow"] = self.recv_window
            params["signature"] = self._sign(params)

        headers = {"X-MBX-APIKEY": self.api_key}
        self.logger.info(
            "API request | method=%s url=%s params=%s",
            method,
            url,
            params,
        )

        try:
            response = requests.request(
                method=method,
                url=url,
                params=params,
                headers=headers,
                timeout=self.timeout,
            )
        except requests.RequestException as exc:
            self.logger.exception("Network failure during API call")
            raise NetworkError(f"Network error during API call: {exc}") from exc

        text_body = response.text
        self.logger.info(
            "API response | status=%s body=%s",
            response.status_code,
            text_body,
        )

        try:
            payload = response.json()
        except ValueError:
            raise ApiError(
                "Non-JSON response from Binance "
                f"(status {response.status_code}): {text_body}"
            )

        if response.status_code >= 400:
            code = payload.get("code")
            message = payload.get("msg", "Unknown API error")
            raise ApiError(f"Binance API error {code}: {message}")

        return payload

    def place_order(self, payload: dict[str, Any]) -> dict[str, Any]:
        return self._request(
            "POST",
            "/fapi/v1/order",
            params=payload,
            signed=True,
        )
