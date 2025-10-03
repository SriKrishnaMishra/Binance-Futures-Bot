"""CLI for TWAP execution on Binance USDT-M Futures

TWAP splits a large order into N equal slices over a duration.

Usage:
  python src/advanced/twap.py BTCUSDT BUY 0.01 --duration 300 --intervals 5
"""
from __future__ import annotations
import argparse
import math
import time

from src.validator import Validator
from src.logger import BotLogger
from src.binance_client import BinanceClient
from src.config import Config


def twap_order(symbol: str, side: str, total_qty: float, duration: int, intervals: int):
    logger = BotLogger()

    # Validation
    Validator.validate_symbol(symbol)
    Validator.validate_side(side)
    Validator.validate_quantity(total_qty)
    Validator.validate_intervals(intervals, Config.TWAP_MIN_INTERVALS, Config.TWAP_MAX_INTERVALS)
    if duration <= 0:
        raise ValueError('Duration must be positive seconds')

    client = BinanceClient()
    slice_qty = total_qty / intervals
    sleep_sec = max(1, math.floor(duration / intervals))

    logger.info(f"Starting TWAP: symbol={symbol} side={side} total={total_qty} intervals={intervals} slice={slice_qty} sleep={sleep_sec}s")

    for i in range(intervals):
        try:
            res = client.place_order(
                symbol=symbol,
                side=side,
                order_type='MARKET',
                quantity=slice_qty,
            )
            logger.info(f"TWAP_SLICE[{i+1}/{intervals}] placed: {res}")
            print({'slice': i + 1, 'response': res})
        except Exception as e:
            logger.error(f"TWAP slice {i+1} failed: {e}")
            raise
        if i < intervals - 1:
            time.sleep(sleep_sec)


def _parse_args():
    p = argparse.ArgumentParser(description='Execute a TWAP order on USDT-M Futures')
    p.add_argument('symbol', type=str)
    p.add_argument('side', type=str, choices=Validator.VALID_SIDES)
    p.add_argument('quantity', type=float, help='Total quantity to execute')
    p.add_argument('--duration', type=int, required=True, help='Total duration in seconds')
    p.add_argument('--intervals', type=int, required=True, help='Number of slices')
    p.add_argument('--live', action='store_true')
    return p.parse_args()


def main():
    args = _parse_args()
    if args.live:
        Config.USE_TESTNET = False  # type: ignore[attr-defined]
    twap_order(args.symbol.upper(), args.side.upper(), float(args.quantity), int(args.duration), int(args.intervals))


if __name__ == '__main__':
    main()
