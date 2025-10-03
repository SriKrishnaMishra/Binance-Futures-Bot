import pytest

from src.validator import Validator


def test_validate_symbol_ok():
    assert Validator.validate_symbol('BTCUSDT') is True


def test_validate_symbol_bad():
    with pytest.raises(ValueError):
        Validator.validate_symbol('btcusd')


def test_validate_side_ok():
    assert Validator.validate_side('BUY') is True
    assert Validator.validate_side('SELL') is True


def test_validate_side_bad():
    with pytest.raises(ValueError):
        Validator.validate_side('HOLD')


def test_validate_quantity_ok():
    assert Validator.validate_quantity(0.001) is True


def test_validate_quantity_bad():
    with pytest.raises(ValueError):
        Validator.validate_quantity(0)


def test_validate_price_ok():
    assert Validator.validate_price(123.45) is True


def test_validate_price_bad():
    with pytest.raises(ValueError):
        Validator.validate_price(-1)


def test_validate_percentage_ok():
    assert Validator.validate_percentage(50) is True


def test_validate_percentage_bad():
    with pytest.raises(ValueError):
        Validator.validate_percentage(150)
