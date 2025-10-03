"""CLI for placing LIMIT orders on Binance USDT-M Futures

Usage:
  python src/limit_orders.py BTCUSDT BUY 0.001 --price 50000 [--tif GTC]
"""
from __future__ import annotations
import argparse

from .validator import Validator
from .logger import BotLogger
from .binance_client import BinanceClient
from .config import Config


def place_limit_order(symbol: str, side: str, quantity: float, price: float, tif: str = 'GTC'):
    logger = BotLogger()

    # Validation
    Validator.validate_symbol(symbol)
    Validator.validate_side(side)
    Validator.validate_quantity(quantity)
    Validator.validate_price(price)

    client = BinanceClient()

    # Optional: set default leverage
    try:
        if Config.DEFAULT_LEVERAGE and Config.DEFAULT_LEVERAGE != 1:
            client.set_leverage(symbol, Config.DEFAULT_LEVERAGE)
    except Exception as e:
        logger.warning(f"Could not set leverage: {e}")

    logger.info(f"Placing LIMIT order: symbol={symbol} side={side} qty={quantity} price={price} tif={tif}")
    try:
        res = client.place_order(
            symbol=symbol,
            side=side,
            order_type='LIMIT',
            quantity=quantity,
            price=price,
            time_in_force=tif
        )
        logger.info(f"ORDER_PLACED: {res}")
        print(res)
    except Exception as e:
        logger.error(f"Order failed: {e}")
        raise


def _parse_args():
    p = argparse.ArgumentParser(description='Place a LIMIT order on Binance USDT-M Futures')
    p.add_argument('symbol', type=str, help='Trading symbol, e.g., BTCUSDT')
    p.add_argument('side', type=str, choices=Validator.VALID_SIDES, help='BUY or SELL')
    p.add_argument('quantity', type=float, help='Order quantity in base asset units')
    p.add_argument('--price', type=float, required=True, help='Limit price')
    p.add_argument('--tif', type=str, default='GTC', choices=['GTC', 'IOC', 'FOK', 'GTX'], help='Time in force')
    p.add_argument('--live', action='store_true', help='Use live environment (default: testnet)')
    return p.parse_args()


def main():
    args = _parse_args()
    if args.live:
        Config.USE_TESTNET = False  # type: ignore[attr-defined]
    place_limit_order(args.symbol.upper(), args.side.upper(), float(args.quantity), float(args.price), args.tif)


if __name__ == '__main__':
    main()
