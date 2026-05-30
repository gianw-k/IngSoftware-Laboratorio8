"""DTOs del borde de mensajeria. Aqui las fechas son strings ISO-8601."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal

from ..domain.entities import RewardAccount, Transaction
from ..domain.value_objects import CardNumber, Money


@dataclass(frozen=True)
class TransactionMessage:
    """Mensaje que el restaurante publica en el broker.

    Campos exigidos por el laboratorio: monto, numero de tarjeta,
    codigo de restaurante, timestamp.
    """

    amount: str
    card_number: str
    restaurant_code: str
    occurred_at: str  # ISO-8601
    currency: str = "USD"

    def to_domain(self) -> Transaction:
        return Transaction(
            amount=Money(Decimal(self.amount), self.currency),
            card=CardNumber(self.card_number),
            restaurant_code=self.restaurant_code,
            occurred_at=datetime.fromisoformat(self.occurred_at),
        )

    @classmethod
    def from_domain(cls, transaction: Transaction) -> "TransactionMessage":
        return cls(
            amount=str(transaction.amount.amount),
            card_number=transaction.card.value,
            restaurant_code=transaction.restaurant_code,
            occurred_at=transaction.occurred_at.isoformat(),
            currency=transaction.amount.currency,
        )


@dataclass(frozen=True)
class RewardNotification:
    """Resultado publicable tras procesar una transaccion."""

    card_masked: str
    points_awarded: int
    cashback: str
    total_points: int
    total_cashback: str
    currency: str

    @classmethod
    def from_account(
        cls,
        account: RewardAccount,
        points_awarded: int,
        cashback_awarded: Money,
    ) -> "RewardNotification":
        return cls(
            card_masked=account.card.masked,
            points_awarded=points_awarded,
            cashback=str(cashback_awarded.amount),
            total_points=account.points,
            total_cashback=str(account.cashback.amount),
            currency=account.cashback.currency,
        )
