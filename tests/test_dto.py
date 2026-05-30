from datetime import datetime, timezone
from decimal import Decimal

from rewards.application.dto import RewardNotification, TransactionMessage
from rewards.domain.entities import RewardAccount, Transaction
from rewards.domain.value_objects import CardNumber, Money


def _message():
    return TransactionMessage(
        amount="42.00",
        card_number="4111111111111111",
        restaurant_code="R-001",
        occurred_at="2026-05-30T12:00:00+00:00",
    )


class TestTransactionMessage:
    def test_to_domain(self):
        txn = _message().to_domain()
        assert isinstance(txn, Transaction)
        assert txn.amount.amount == Decimal("42.00")
        assert txn.card.value == "4111111111111111"

    def test_from_domain_round_trip(self):
        original = _message()
        txn = original.to_domain()
        rebuilt = TransactionMessage.from_domain(txn)
        assert rebuilt.card_number == original.card_number
        assert rebuilt.restaurant_code == original.restaurant_code
        assert rebuilt.amount == "42.00"
        assert rebuilt.to_domain().amount.amount == Decimal("42.00")


class TestRewardNotification:
    def test_from_account(self):
        account = RewardAccount(card=CardNumber("4111111111111111"))
        account.points = 150
        account.cashback = Money("2.50")
        notif = RewardNotification.from_account(account, 50, Money("1.00"))
        assert notif.card_masked == "************1111"
        assert notif.points_awarded == 50
        assert notif.cashback == "1.00"
        assert notif.total_points == 150
        assert notif.total_cashback == "2.50"
        assert notif.currency == "USD"
