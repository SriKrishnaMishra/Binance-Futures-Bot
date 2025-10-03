"""CLI for placing MARKET orders on Binance USDT-M Futures

Usage:
  python src/market_orders.py BTCUSDT BUY 0.001 [--reduce-only]
  python src/market_orders.py ETHUSDT SELL 0.01
"""
from __future__ import annotations
import argparse
from typing import Optional

from src.validator import Validator
from src.logger import BotLogger
from src.binance_client import BinanceClient
from src.config import Config


def place_market_order(symbol: str, side: str, quantity: float, reduce_only: Optional[bool] = None):
    logger = BotLogger()

    # Validation
    Validator.validate_symbol(symbol)
    Validator.validate_side(side)
    Validator.validate_quantity(quantity)

    client = BinanceClient()

    # Optional: set default leverage if provided
    try:
        if Config.DEFAULT_LEVERAGE and Config.DEFAULT_LEVERAGE != 1:
            client.set_leverage(symbol, Config.DEFAULT_LEVERAGE)
    except Exception as e:
        logger.warning(f"Could not set leverage: {e}")

    logger.info(f"Placing MARKET order: symbol={symbol} side={side} qty={quantity} reduce_only={reduce_only}")
    try:
        res = client.place_order(
            symbol=symbol,
            side=side,
            order_type='MARKET',
            quantity=quantity,
            reduce_only=reduce_only,
        )
        logger.info(f"ORDER_PLACED: {res}")
        print(res)
    except Exception as e:
        logger.error(f"Order failed: {e}")
        raise


def _parse_args():
    p = argparse.ArgumentParser(description='Place a MARKET order on Binance USDT-M Futures')
    p.add_argument('symbol', type=str, help='Trading symbol, e.g., BTCUSDT')
    p.add_argument('side', type=str, choices=Validator.VALID_SIDES, help='BUY or SELL')
    p.add_argument('quantity', type=float, help='Order quantity in base asset units')
    p.add_argument('--reduce-only', action='store_true', help='If set, mark order as reduce-only')
    p.add_argument('--live', action='store_true', help='Use live environment (default: testnet)')
    return p.parse_args()


def main():
    args = _parse_args()
    # Switch environment if requested
    if args.live:
        Config.USE_TESTNET = False  # type: ignore[attr-defined]
    place_market_order(args.symbol.upper(), args.side.upper(), float(args.quantity), args.reduce_only)


if __name__ == '__main__':
    main()
