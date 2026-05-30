from datetime import datetime, timezone
from decimal import Decimal

from rewards.domain.entities import Transaction
from rewards.domain.reward_policy import RewardPolicy
from rewards.domain.value_objects import CardNumber, Money


def _txn(amount):
    return Transaction(
        amount=Money(amount),
        card=CardNumber("4111111111111111"),
        restaurant_code="R-001",
        occurred_at=datetime.now(timezone.utc),
    )


class TestRewardPolicy:
    def test_base_points_floor(self):
        reward = RewardPolicy().calculate(_txn("49.99"))
        assert reward.points == 49

    def test_bonus_applied_at_threshold(self):
        reward = RewardPolicy().calculate(_txn("100.00"))
        # 100 base + 50 bonus
        assert reward.points == 150

    def test_no_bonus_below_threshold(self):
        reward = RewardPolicy().calculate(_txn("99.99"))
        assert reward.points == 99

    def test_cashback_floor_rounding(self):
        # 33.33 * 0.02 = 0.6666 -> floor 0.66
        reward = RewardPolicy().calculate(_txn("33.33"))
        assert reward.cashback.amount == Decimal("0.66")

    def test_cashback_currency_matches(self):
        reward = RewardPolicy().calculate(
            Transaction(
                Money("10", "EUR"),
                CardNumber("4111111111111111"),
                "R-001",
                datetime.now(timezone.utc),
            )
        )
        assert reward.cashback.currency == "EUR"

    def test_custom_policy(self):
        policy = RewardPolicy(
            points_per_unit=2,
            bonus_threshold=Decimal("10"),
            bonus_points=5,
            cashback_rate=Decimal("0.10"),
        )
        reward = policy.calculate(_txn("10.00"))
        assert reward.points == 25  # 10*2 + 5
        assert reward.cashback.amount == Decimal("1.00")
