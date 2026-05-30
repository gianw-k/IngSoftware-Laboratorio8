"""Repositorio de cuentas en memoria (para pruebas y demo)."""

from __future__ import annotations

from ..application.ports import RewardAccountRepository
from ..domain.entities import RewardAccount


class InMemoryRewardAccountRepository(RewardAccountRepository):
    """Implementacion en memoria de :class:`RewardAccountRepository`."""

    def __init__(self) -> None:
        self._store: dict[str, RewardAccount] = {}

    def get(self, account_id: str) -> RewardAccount | None:
        return self._store.get(account_id)

    def save(self, account: RewardAccount) -> None:
        self._store[account.account_id] = account

    def __len__(self) -> int:
        return len(self._store)
