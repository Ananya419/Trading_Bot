"""
Binance Futures Testnet API client.
Handles authentication (HMAC-SHA256), request signing, and HTTP communication.
"""

import hashlib
import hmac
import logging
import time
from typing import Any, Dict, Optional
from urllib.parse import urlencode

import requests

logger = logging.getLogger("trading_bot.client")

# Binance Futures Demo Trading base URL
BASE_URL = "https://demo-fapi.binance.com"

# API endpoints
ENDPOINTS = {
    "order": "/fapi/v1/order",
    "server_time": "/fapi/v1/time",
    "exchange_info": "/fapi/v1/exchangeInfo",
}


class BinanceAPIError(Exception):
    """Raised when the Binance API returns an error response."""

    def __init__(self, status_code: int, code: int, message: str):
        self.status_code = status_code
        self.code = code
        self.message = message
        super().__init__(f"Binance API Error [{code}]: {message} (HTTP {status_code})")


class BinanceFuturesClient:
    """
    Client wrapper for Binance Futures Testnet API.

    Handles request signing, timestamp synchronization, and structured error handling.
    """

    def __init__(self, api_key: str, api_secret: str, base_url: str = BASE_URL):
        """
        Initialize the Binance Futures client.

        Args:
            api_key: Binance Testnet API key.
            api_secret: Binance Testnet API secret.
            base_url: API base URL (defaults to testnet).
        """
        if not api_key or not api_secret:
            raise ValueError("API key and secret are required. Set BINANCE_TESTNET_API_KEY and BINANCE_TESTNET_API_SECRET.")

        self.api_key = api_key
        self.api_secret = api_secret
        self.base_url = base_url.rstrip("/")
        self.session = requests.Session()
        self.session.headers.update({
            "X-MBX-APIKEY": self.api_key,
            "Content-Type": "application/x-www-form-urlencoded",
        })
        self._time_offset = 0  # ms offset between local time and server time

        logger.info("BinanceFuturesClient initialized (base_url=%s)", self.base_url)

    def _get_timestamp(self) -> int:
        """Get the current timestamp in milliseconds, adjusted for server offset."""
        return int(time.time() * 1000) + self._time_offset

    def _sign(self, params: Dict[str, Any]) -> str:
        """
        Generate HMAC-SHA256 signature for the given parameters.

        Args:
            params: Request parameters to sign.

        Returns:
            Hex-encoded signature string.
        """
        query_string = urlencode(params)
        signature = hmac.new(
            self.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()
        return signature

    def _request(
        self,
        method: str,
        endpoint: str,
        params: Optional[Dict[str, Any]] = None,
        signed: bool = True,
    ) -> Dict[str, Any]:
        """
        Send an HTTP request to the Binance API.

        Args:
            method: HTTP method (GET, POST, DELETE).
            endpoint: API endpoint path.
            params: Request parameters.
            signed: Whether to sign the request.

        Returns:
            Parsed JSON response as a dict.

        Raises:
            BinanceAPIError: If Binance returns an error response.
            requests.RequestException: On network failures.
        """
        url = f"{self.base_url}{endpoint}"
        params = params or {}

        if signed:
            params["timestamp"] = self._get_timestamp()
            params["recvWindow"] = 10000
            params["signature"] = self._sign(params)

        logger.debug("API Request: %s %s | params=%s", method, endpoint, {k: v for k, v in params.items() if k != "signature"})

        try:
            response = self.session.request(
                method=method,
                url=url,
                params=params if method == "GET" else None,
                data=urlencode(params) if method != "GET" else None,
                timeout=30,
            )
        except requests.ConnectionError as e:
            logger.error("Network connection error: %s", e)
            raise
        except requests.Timeout as e:
            logger.error("Request timeout: %s", e)
            raise
        except requests.RequestException as e:
            logger.error("Request failed: %s", e)
            raise

        # Log the raw response
        logger.debug("API Response: HTTP %d | body=%s", response.status_code, response.text[:500])

        # Parse response
        try:
            data = response.json()
        except ValueError:
            logger.error("Failed to parse JSON response: %s", response.text[:200])
            raise BinanceAPIError(response.status_code, -1, "Invalid JSON response from API")

        # Check for API errors
        if response.status_code >= 400 or "code" in data and data.get("code", 0) < 0:
            error_code = data.get("code", -1)
            error_msg = data.get("msg", "Unknown error")
            logger.error("API error: code=%s, msg=%s, http_status=%d", error_code, error_msg, response.status_code)
            raise BinanceAPIError(response.status_code, error_code, error_msg)

        return data

    def sync_time(self) -> None:
        """
        Synchronize local time with Binance server time.
        Compensates for clock drift to avoid timestamp errors.
        """
        try:
            server_data = self._request("GET", ENDPOINTS["server_time"], signed=False)
            server_time = server_data["serverTime"]
            local_time = int(time.time() * 1000)
            self._time_offset = server_time - local_time
            logger.info("Time synced with server (offset: %dms)", self._time_offset)
        except Exception as e:
            logger.warning("Failed to sync time with server: %s. Using local time.", e)
            self._time_offset = 0

    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: float,
        price: Optional[float] = None,
        stop_price: Optional[float] = None,
        time_in_force: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Place an order on Binance Futures Testnet.

        Args:
            symbol: Trading pair (e.g., BTCUSDT).
            side: Order side (BUY or SELL).
            order_type: Type of order (MARKET, LIMIT, STOP).
            quantity: Order quantity.
            price: Limit price (required for LIMIT and STOP orders).
            stop_price: Stop trigger price (required for STOP orders).
            time_in_force: Time in force (GTC, IOC, FOK). Required for LIMIT.

        Returns:
            Order response dict from the API.
        """
        params: Dict[str, Any] = {
            "symbol": symbol,
            "side": side,
            "type": order_type,
            "quantity": quantity,
        }

        if price is not None:
            params["price"] = price

        if stop_price is not None:
            params["stopPrice"] = stop_price

        if time_in_force is not None:
            params["timeInForce"] = time_in_force

        logger.info(
            "Placing order: symbol=%s, side=%s, type=%s, qty=%s, price=%s, stopPrice=%s",
            symbol, side, order_type, quantity, price, stop_price,
        )

        response = self._request("POST", ENDPOINTS["order"], params=params)

        logger.info(
            "Order placed successfully: orderId=%s, status=%s",
            response.get("orderId"),
            response.get("status"),
        )

        return response
