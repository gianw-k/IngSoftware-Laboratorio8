from decimal import Decimal

from rewards.application.dto import TransactionMessage
from rewards.application.process_transaction import ProcessTransaction
from rewards.infrastructure.in_memory_notifier import (
    InMemoryNotificationPublisher,
)
from rewards.infrastructure.in_memory_repository import (
    InMemoryRewardAccountRepository,
)


def _message(amount="50.00"):
    return TransactionMessage(
        amount=amount,
        card_number="4111111111111111",
        restaurant_code="R-001",
        occurred_at="2026-05-30T12:00:00+00:00",
    )


def test_handle_creates_account_and_notifies():
    repo = InMemoryRewardAccountRepository()
    notifier = InMemoryNotificationPublisher()
    use_case = ProcessTransaction(repo, notifier=notifier)

    notification = use_case.handle(_message("50.00"))

    assert notification.total_points == 50
    assert len(notifier.published) == 1
    assert repo.get("4111111111111111").points == 50


def test_handle_accumulates_on_existing_account():
    repo = InMemoryRewardAccountRepository()
    use_case = ProcessTransaction(repo)

    use_case.handle(_message("50.00"))
    second = use_case.handle(_message("50.00"))

    assert second.total_points == 100
    assert repo.get("4111111111111111").cashback.amount == Decimal("2.00")


def test_handle_without_notifier_does_not_fail():
    repo = InMemoryRewardAccountRepository()
    use_case = ProcessTransaction(repo)
    notification = use_case.handle(_message("10.00"))
    assert notification.points_awarded == 10
