"""CLI for simple Grid Trading on Binance USDT-M Futures

Places a set of limit buy orders between lower..mid and limit sell orders between mid..upper.
Investment is split evenly across grids, using current price to determine mid.

Usage:
  python src/advanced/grid_orders.py BTCUSDT --lower 60000 --upper 70000 --grids 5 --investment 100
"""
from __future__ import annotations
import argparse
from typing import List

from src.validator import Validator
from src.logger import BotLogger
from src.binance_client import BinanceClient
from src.config import Config


def linspace(start: float, stop: float, num: int) -> List[float]:
    if num < 2:
        return [start]
    step = (stop - start) / (num - 1)
    return [start + i * step for i in range(num)]


def grid_trading(symbol: str, lower: float, upper: float, grids: int, investment_usdt: float):
    logger = BotLogger()

    # Validation
    Validator.validate_symbol(symbol)
    Validator.validate_price(lower)
    Validator.validate_price(upper)
    if upper <= lower:
        raise ValueError('upper must be greater than lower')
    Validator.validate_intervals(grids, Config.GRID_MIN_LEVELS, Config.GRID_MAX_LEVELS)
    Validator.validate_price(investment_usdt)

    client = BinanceClient()
    # Get current price to split buy/sell around it
    px = float(client.ticker_price(symbol)['price'])

    levels = linspace(lower, upper, grids)
    per_level_usdt = investment_usdt / grids

    logger.info(f"Grid setup: symbol={symbol} lower={lower} upper={upper} grids={grids} per_level={per_level_usdt} mid={px}")

    placed = []
    for lvl in levels:
        if lvl < px:
            # buy limit below price
            qty = per_level_usdt / lvl
            try:
                res = client.place_order(symbol=symbol, side='BUY', order_type='LIMIT', quantity=qty, price=lvl, time_in_force='GTC')
                placed.append(res)
                logger.info(f"GRID_BUY placed at {lvl}: {res}")
            except Exception as e:
                logger.error(f"GRID_BUY at {lvl} failed: {e}")
                raise
        elif lvl > px:
            # sell limit above price
            qty = per_level_usdt / lvl
            try:
                res = client.place_order(symbol=symbol, side='SELL', order_type='LIMIT', quantity=qty, price=lvl, time_in_force='GTC')
                placed.append(res)
                logger.info(f"GRID_SELL placed at {lvl}: {res}")
            except Exception as e:
                logger.error(f"GRID_SELL at {lvl} failed: {e}")
                raise
        else:
            logger.info(f"Skipping exact mid level {lvl}")

    print({'placed': placed, 'levels': levels, 'mid': px})


def _parse_args():
    p = argparse.ArgumentParser(description='Place a simple grid of limit orders on USDT-M Futures')
    p.add_argument('symbol', type=str)
    p.add_argument('--lower', type=float, required=True)
    p.add_argument('--upper', type=float, required=True)
    p.add_argument('--grids', type=int, required=True)
    p.add_argument('--investment', type=float, required=True, help='Total USDT to allocate across grids')
    p.add_argument('--live', action='store_true')
    return p.parse_args()


def main():
    args = _parse_args()
    if args.live:
        Config.USE_TESTNET = False  # type: ignore[attr-defined]
    grid_trading(args.symbol.upper(), float(args.lower), float(args.upper), int(args.grids), float(args.investment))


if __name__ == '__main__':
    main()
