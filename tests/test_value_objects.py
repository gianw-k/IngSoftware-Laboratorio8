from decimal import Decimal

import pytest

from rewards.domain.exceptions import CurrencyMismatchError, InvalidCardNumberError
from rewards.domain.value_objects import CardNumber, Money


class TestMoney:
    def test_from_string_and_quantize(self):
        m = Money("10.5")
        assert m.amount == Decimal("10.50")
        assert m.currency == "USD"

    def test_zero_factory(self):
        assert Money.zero("eur").amount == Decimal("0.00")
        assert Money.zero("eur").currency == "EUR"

    def test_negative_raises(self):
        with pytest.raises(ValueError):
            Money(Decimal("-1"))

    def test_empty_currency_raises(self):
        with pytest.raises(ValueError):
            Money(Decimal("1"), "  ")

    def test_invalid_amount_raises(self):
        with pytest.raises(ValueError):
            Money("abc")

    def test_add_same_currency(self):
        assert Money("1.10").add(Money("2.20")).amount == Decimal("3.30")

    def test_add_currency_mismatch_raises(self):
        with pytest.raises(CurrencyMismatchError):
            Money("1", "USD").add(Money("1", "EUR"))

    def test_multiply(self):
        assert Money("2.00").multiply("3").amount == Decimal("6.00")

    def test_str(self):
        assert str(Money("5", "usd")) == "5.00 USD"


class TestCardNumber:
    def test_valid_strips_spaces_and_dashes(self):
        c = CardNumber("4111-1111 1111-1111")
        assert c.value == "4111111111111111"

    def test_masked(self):
        assert CardNumber("4111111111111111").masked == "************1111"

    def test_str_is_masked(self):
        assert str(CardNumber("4111111111111111")).endswith("1111")

    def test_none_raises(self):
        with pytest.raises(InvalidCardNumberError):
            CardNumber(None)

    def test_non_digit_raises(self):
        with pytest.raises(InvalidCardNumberError):
            CardNumber("4111abc111111111")

    def test_too_short_raises(self):
        with pytest.raises(InvalidCardNumberError):
            CardNumber("123")

    def test_too_long_raises(self):
        with pytest.raises(InvalidCardNumberError):
            CardNumber("1" * 20)
