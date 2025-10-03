"""Binance USDT-M Futures REST client (requests-based)

Usage examples:
  python src/binance_client.py --test
"""
from __future__ import annotations
import time
import hmac
import hashlib
import requests
from typing import Any, Dict, Optional

from src.config import Config
from src.logger import BotLogger


class BinanceClient:
    """Minimal Binance Futures REST client for order placement"""

    def __init__(self, api_key: Optional[str] = None, api_secret: Optional[str] = None, use_testnet: Optional[bool] = None):
        self.api_key = api_key or Config.API_KEY
        self.api_secret = (api_secret or Config.API_SECRET).encode()
        self.use_testnet = Config.USE_TESTNET if use_testnet is None else use_testnet
        self.base_url = Config.TESTNET_URL if self.use_testnet else Config.BASE_URL
        self.session = requests.Session()
        self.logger = BotLogger()

    # -------- Internal helpers --------
    def _headers(self) -> Dict[str, str]:
        return {
            'X-MBX-APIKEY': self.api_key,
            'Content-Type': 'application/x-www-form-urlencoded'
        }

    def _sign(self, params: Dict[str, Any]) -> str:
        query = "&".join([f"{k}={params[k]}" for k in sorted(params)])
        return hmac.new(self.api_secret, query.encode('utf-8'), hashlib.sha256).hexdigest()

    def _request(self, method: str, path: str, signed: bool = False, params: Optional[Dict[str, Any]] = None) -> Any:
        url = f"{self.base_url}{path}"
        params = params or {}

        if signed:
            params['timestamp'] = int(time.time() * 1000)
            params['recvWindow'] = params.get('recvWindow', 5000)
            params['signature'] = self._sign(params)

        # Build a safe, concise params dict for logging
        safe_params = {k: (v[:6] + '...' if isinstance(v, str) and len(v) > 12 else v) for k, v in params.items()}
        self.logger.info(f"HTTP {method} {path} params={safe_params}")

        resp = self.session.request(method, url, params=params, headers=self._headers(), timeout=30)
        if resp.status_code >= 400:
            self.logger.error(f"HTTP {resp.status_code}: {resp.text}")
            resp.raise_for_status()
        return resp.json()

    # -------- Public API --------
    def ping(self) -> Any:
        return self._request('GET', '/fapi/v1/ping')

    def exchange_info(self) -> Any:
        return self._request('GET', '/fapi/v1/exchangeInfo')

    def ticker_price(self, symbol: str) -> Any:
        return self._request('GET', '/fapi/v1/ticker/price', params={'symbol': symbol})

    def set_leverage(self, symbol: str, leverage: int) -> Any:
        return self._request('POST', '/fapi/v1/leverage', signed=True, params={
            'symbol': symbol,
            'leverage': leverage
        })

    def place_order(self,
                    symbol: str,
                    side: str,
                    order_type: str,
                    quantity: float,
                    stop_price: Optional[float] = None,
                    price: Optional[float] = None,
                    time_in_force: Optional[str] = None,
                    reduce_only: Optional[bool] = None,
                    position_side: Optional[str] = None) -> Any:
        """Place an order on USDT-M Futures
        Docs: https://binance-docs.github.io/apidocs/futures/en/#new-order-trade
        """
        params: Dict[str, Any] = {
            'symbol': symbol,
            'side': side,
            'type': order_type,
            'quantity': quantity,
        }
        if price is not None:
            params['price'] = price
        if stop_price is not None:
            params['stopPrice'] = stop_price
        if time_in_force is not None:
            params['timeInForce'] = time_in_force
        if reduce_only is not None:
            params['reduceOnly'] = str(reduce_only).lower()
        if position_side is not None:
            params['positionSide'] = position_side

        return self._request('POST', '/fapi/v1/order', signed=True, params=params)

    def get_order(self, symbol: str, order_id: int) -> Any:
        return self._request('GET', '/fapi/v1/order', signed=True, params={'symbol': symbol, 'orderId': order_id})

    def cancel_order(self, symbol: str, order_id: int) -> Any:
        return self._request('DELETE', '/fapi/v1/order', signed=True, params={'symbol': symbol, 'orderId': order_id})


def _cli_test():
    import argparse
    p = argparse.ArgumentParser(description='Test Binance Futures client connectivity')
    p.add_argument('--live', action='store_true', help='Use live environment (default: testnet)')
    # Accept --test as a no-op alias for clarity
    p.add_argument('--test', action='store_true', help='Use testnet (default)')
    args = p.parse_args()

    client = BinanceClient(use_testnet=not args.live)
    out = client.ping()
    print('Ping OK:', out)


if __name__ == '__main__':
    _cli_test()
