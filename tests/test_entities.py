from datetime import datetime, timezone
from decimal import Decimal

import pytest

from rewards.domain.entities import Reward, RewardAccount, Transaction
from rewards.domain.exceptions import (
    CurrencyMismatchError,
    InvalidTransactionError,
)
from rewards.domain.value_objects import CardNumber, Money


def _card():
    return CardNumber("4111111111111111")


def _txn(amount="50.00", restaurant="R-001"):
    return Transaction(
        amount=Money(amount),
        card=_card(),
        restaurant_code=restaurant,
        occurred_at=datetime.now(timezone.utc),
    )


class TestTransaction:
    def test_valid(self):
        assert _txn().restaurant_code == "R-001"

    def test_zero_amount_raises(self):
        with pytest.raises(InvalidTransactionError):
            _txn(amount="0")

    def test_blank_restaurant_raises(self):
        with pytest.raises(InvalidTransactionError):
            _txn(restaurant="  ")

    def test_bad_occurred_at_raises(self):
        with pytest.raises(InvalidTransactionError):
            Transaction(Money("1"), _card(), "R", "not-a-datetime")


class TestReward:
    def test_negative_points_raises(self):
        with pytest.raises(ValueError):
            Reward(points=-1, cashback=Money.zero())


class TestRewardAccount:
    def test_apply_accumulates(self):
        account = RewardAccount(card=_card())
        account.apply(Reward(10, Money("1.00")))
        account.apply(Reward(5, Money("0.50")))
        assert account.points == 15
        assert account.cashback.amount == Decimal("1.50")
        assert account.updated_at is not None

    def test_apply_currency_mismatch_raises(self):
        account = RewardAccount(card=_card(), cashback=Money.zero("USD"))
        with pytest.raises(CurrencyMismatchError):
            account.apply(Reward(1, Money("1", "EUR")))

    def test_account_id_is_card_value(self):
        account = RewardAccount(card=_card())
        assert account.account_id == "4111111111111111"
