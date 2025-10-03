"""Input validation utilities"""
import re
from typing import Union


class Validator:
    """Input validation for trading parameters"""

    SYMBOL_PATTERN = re.compile(r'^[A-Z]{3,10}USDT$')
    VALID_SIDES = ['BUY', 'SELL']
    VALID_ORDER_TYPES = ['MARKET', 'LIMIT', 'STOP', 'STOP_MARKET', 'TAKE_PROFIT', 'TAKE_PROFIT_MARKET']

    @staticmethod
    def validate_symbol(symbol: str) -> bool:
        """Validate trading symbol"""
        if not isinstance(symbol, str):
            raise ValueError(f"Symbol must be string, got {type(symbol)}")

        symbol = symbol.upper()
        if not Validator.SYMBOL_PATTERN.match(symbol):
            raise ValueError(f"Invalid symbol format: {symbol}. Must be like BTCUSDT")

        return True

    @staticmethod
    def validate_side(side: str) -> bool:
        """Validate order side (BUY/SELL)"""
        if not isinstance(side, str):
            raise ValueError(f"Side must be string, got {type(side)}")

        side = side.upper()
        if side not in Validator.VALID_SIDES:
            raise ValueError(f"Invalid side: {side}. Must be BUY or SELL")

        return True

    @staticmethod
    def validate_quantity(quantity: Union[float, int]) -> bool:
        """Validate order quantity"""
        try:
            qty = float(quantity)
        except (ValueError, TypeError):
            raise ValueError(f"Invalid quantity: {quantity}. Must be numeric")

        if qty <= 0:
            raise ValueError(f"Quantity must be positive, got {qty}")

        return True

    @staticmethod
    def validate_price(price: Union[float, int]) -> bool:
        """Validate price"""
        try:
            p = float(price)
        except (ValueError, TypeError):
            raise ValueError(f"Invalid price: {price}. Must be numeric")

        if p <= 0:
            raise ValueError(f"Price must be positive, got {p}")

        return True

    @staticmethod
    def validate_percentage(percentage: Union[float, int]) -> bool:
        """Validate percentage (0-100)"""
        try:
            pct = float(percentage)
        except (ValueError, TypeError):
            raise ValueError(f"Invalid percentage: {percentage}. Must be numeric")

        if not 0 <= pct <= 100:
            raise ValueError(f"Percentage must be between 0 and 100, got {pct}")

        return True

    @staticmethod
    def validate_intervals(intervals: int, min_val: int = 2, max_val: int = 100) -> bool:
        """Validate number of intervals"""
        if not isinstance(intervals, int):
            raise ValueError(f"Intervals must be integer, got {type(intervals)}")

        if not min_val <= intervals <= max_val:
            raise ValueError(f"Intervals must be between {min_val} and {max_val}, got {intervals}")

        return True
