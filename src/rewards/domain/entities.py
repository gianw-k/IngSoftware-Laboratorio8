"""Entidades del dominio."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone

from .exceptions import InvalidTransactionError
from .value_objects import CardNumber, Money


@dataclass(frozen=True)
class Transaction:
    """Una cena registrada por un restaurante."""

    amount: Money
    card: CardNumber
    restaurant_code: str
    occurred_at: datetime

    def __post_init__(self) -> None:
        if self.amount is None or self.amount.amount <= 0:
            raise InvalidTransactionError("el monto debe ser mayor a cero")
        if not self.restaurant_code or not self.restaurant_code.strip():
            raise InvalidTransactionError("se requiere el codigo de restaurante")
        if not isinstance(self.occurred_at, datetime):
            raise InvalidTransactionError("occurred_at debe ser datetime")


@dataclass(frozen=True)
class Reward:
    """Recompensa calculada para una transaccion."""

    points: int
    cashback: Money

    def __post_init__(self) -> None:
        if self.points < 0:
            raise ValueError("los puntos no pueden ser negativos")


@dataclass
class RewardAccount:
    """Cuenta de recompensas de un cliente, identificada por su tarjeta."""

    card: CardNumber
    points: int = 0
    cashback: Money = field(default_factory=lambda: Money.zero("USD"))
    updated_at: datetime | None = None

    def apply(self, reward: Reward) -> None:
        """Acumula una recompensa. Lanza si la moneda del cashback no coincide."""
        self.points += reward.points
        self.cashback = self.cashback.add(reward.cashback)
        self.updated_at = datetime.now(timezone.utc)

    @property
    def account_id(self) -> str:
        return self.card.value
