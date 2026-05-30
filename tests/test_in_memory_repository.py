from rewards.domain.entities import RewardAccount
from rewards.domain.value_objects import CardNumber
from rewards.infrastructure.in_memory_repository import (
    InMemoryRewardAccountRepository,
)


def test_get_missing_returns_none():
    repo = InMemoryRewardAccountRepository()
    assert repo.get("nope") is None


def test_save_and_get():
    repo = InMemoryRewardAccountRepository()
    account = RewardAccount(card=CardNumber("4111111111111111"))
    repo.save(account)
    assert repo.get("4111111111111111") is account
    assert len(repo) == 1
