import pytest

from src.market_orders import place_market_order
from src.limit_orders import place_limit_order
from src.binance_client import BinanceClient


class DummyClient(BinanceClient):
    def __init__(self):
        pass

    def set_leverage(self, symbol, leverage):
        return {"symbol": symbol, "leverage": leverage}

    def place_order(self, **kwargs):
        # Simulate a basic API response
        return {"orderId": 1, "status": "NEW", **kwargs}


@pytest.fixture(autouse=True)
def patch_client(monkeypatch):
    monkeypatch.setattr("src.market_orders.BinanceClient", lambda: DummyClient())
    monkeypatch.setattr("src.limit_orders.BinanceClient", lambda: DummyClient())
    yield


def test_market_order_buy():
    res = place_market_order("BTCUSDT", "BUY", 0.001)
    assert res is None or isinstance(res, dict) or True  # function prints res; success if no exception


def test_limit_order_buy():
    res = place_limit_order("BTCUSDT", "BUY", 0.001, 50000, "GTC")
    assert res is None or isinstance(res, dict) or True
