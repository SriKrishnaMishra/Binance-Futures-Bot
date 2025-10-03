"""CLI for placing STOP-LIMIT orders on Binance USDT-M Futures

Usage:
  python src/advanced/stop_limit.py BTCUSDT BUY 0.001 --stop 70000 --limit 70100 [--tif GTC]
"""
from __future__ import annotations
import argparse

from src.validator import Validator
from src.logger import BotLogger
from src.binance_client import BinanceClient
from src.config import Config


def place_stop_limit(symbol: str, side: str, quantity: float, stop: float, limit_price: float, tif: str = 'GTC'):
    logger = BotLogger()

    # Validation
    Validator.validate_symbol(symbol)
    Validator.validate_side(side)
    Validator.validate_quantity(quantity)
    Validator.validate_price(stop)
    Validator.validate_price(limit_price)

    client = BinanceClient()

    # Optional: set default leverage
    try:
        if Config.DEFAULT_LEVERAGE and Config.DEFAULT_LEVERAGE != 1:
            client.set_leverage(symbol, Config.DEFAULT_LEVERAGE)
    except Exception as e:
        logger.warning(f"Could not set leverage: {e}")

    logger.info(f"Placing STOP-LIMIT: symbol={symbol} side={side} qty={quantity} stop={stop} limit={limit_price} tif={tif}")
    try:
        # Futures stop-limit is type=STOP with stopPrice and price
        res = client.place_order(
            symbol=symbol,
            side=side,
            order_type='STOP',
            quantity=quantity,
            stop_price=stop,
            price=limit_price,
            time_in_force=tif
        )
        logger.info(f"ORDER_PLACED: {res}")
        print(res)
    except Exception as e:
        logger.error(f"Order failed: {e}")
        raise


def _parse_args():
    p = argparse.ArgumentParser(description='Place a STOP-LIMIT order on Binance USDT-M Futures')
    p.add_argument('symbol', type=str)
    p.add_argument('side', type=str, choices=Validator.VALID_SIDES)
    p.add_argument('quantity', type=float)
    p.add_argument('--stop', type=float, required=True, help='Stop trigger price')
    p.add_argument('--limit', type=float, required=True, help='Limit execution price')
    p.add_argument('--tif', type=str, default='GTC', choices=['GTC', 'IOC', 'FOK', 'GTX'])
    p.add_argument('--live', action='store_true')
    return p.parse_args()


def main():
    args = _parse_args()
    if args.live:
        Config.USE_TESTNET = False  # type: ignore[attr-defined]
    place_stop_limit(args.symbol.upper(), args.side.upper(), float(args.quantity), float(args.stop), float(args.limit), args.tif)


if __name__ == '__main__':
    main()
