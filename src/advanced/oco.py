"""CLI for placing OCO-like protection (TP + SL) on Binance USDT-M Futures

Note: Binance USDT-M Futures API doesn't have a direct OCO endpoint like Spot.
This script places two reduce-only exit orders: a TAKE_PROFIT_MARKET and a STOP_MARKET.
You should monitor fills and cancel the other leg when one executes.

Usage:
  python src/advanced/oco.py BTCUSDT SELL 0.001 --tp 80000 --sl 60000
"""
from __future__ import annotations
import argparse

from src.validator import Validator
from src.logger import BotLogger
from src.binance_client import BinanceClient
from src.config import Config


def place_oco(symbol: str, side: str, quantity: float, tp: float, sl: float):
    logger = BotLogger()

    # Validation
    Validator.validate_symbol(symbol)
    Validator.validate_side(side)
    Validator.validate_quantity(quantity)
    Validator.validate_price(tp)
    Validator.validate_price(sl)

    client = BinanceClient()

    # Decide exit sides (reduce-only): if side was BUY (long), exits are SELL; if side was SELL (short), exits are BUY
    exit_side = 'SELL' if side.upper() == 'BUY' else 'BUY'

    logger.info(f"Placing OCO-like exits: TP_MARKET at {tp}, SL_MARKET at {sl}, side={exit_side}, qty={quantity}")
    try:
        tp_res = client.place_order(
            symbol=symbol,
            side=exit_side,
            order_type='TAKE_PROFIT_MARKET',
            quantity=quantity,
            stop_price=tp,
            reduce_only=True,
        )
        sl_res = client.place_order(
            symbol=symbol,
            side=exit_side,
            order_type='STOP_MARKET',
            quantity=quantity,
            stop_price=sl,
            reduce_only=True,
        )
        logger.info(f"OCO_ORDERS_PLACED: tp={tp_res}, sl={sl_res}")
        print({'take_profit': tp_res, 'stop_loss': sl_res})
    except Exception as e:
        logger.error(f"OCO placement failed: {e}")
        raise


def _parse_args():
    p = argparse.ArgumentParser(description='Place OCO-like protection orders (TP + SL) on USDT-M Futures')
    p.add_argument('symbol', type=str)
    p.add_argument('side', type=str, choices=Validator.VALID_SIDES, help='Original entry side (BUY for long, SELL for short)')
    p.add_argument('quantity', type=float)
    p.add_argument('--tp', type=float, required=True, help='Take-profit trigger price')
    p.add_argument('--sl', type=float, required=True, help='Stop-loss trigger price')
    p.add_argument('--live', action='store_true')
    return p.parse_args()


def main():
    args = _parse_args()
    if args.live:
        Config.USE_TESTNET = False  # type: ignore[attr-defined]
    place_oco(args.symbol.upper(), args.side.upper(), float(args.quantity), float(args.tp), float(args.sl))


if __name__ == '__main__':
    main()
