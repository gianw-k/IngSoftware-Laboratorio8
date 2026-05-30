"""Politica de calculo de recompensas (configurable)."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal, ROUND_DOWN

from .entities import Reward, Transaction
from .value_objects import Money


@dataclass(frozen=True)
class RewardPolicy:
    """Calcula puntos y cashback a partir de una transaccion.

    Reglas (todas configurables):
      - puntos base: ``points_per_unit`` por cada unidad monetaria (piso).
      - bono: si el monto >= ``bonus_threshold`` se suman ``bonus_points``.
      - cashback: ``cashback_rate`` del monto, redondeado hacia abajo a 2 decimales.
    """

    points_per_unit: int = 1
    bonus_threshold: Decimal = Decimal("100")
    bonus_points: int = 50
    cashback_rate: Decimal = Decimal("0.02")

    def calculate(self, transaction: Transaction) -> Reward:
        amount = transaction.amount.amount

        base_points = int(amount.to_integral_value(rounding=ROUND_DOWN))
        points = base_points * self.points_per_unit
        if amount >= self.bonus_threshold:
            points += self.bonus_points

        raw_cashback = amount * self.cashback_rate
        cashback_amount = raw_cashback.quantize(Decimal("0.01"), rounding=ROUND_DOWN)
        cashback = Money(cashback_amount, transaction.amount.currency)

        return Reward(points=points, cashback=cashback)
