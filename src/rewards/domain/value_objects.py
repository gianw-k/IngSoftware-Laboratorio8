"""Objetos de valor inmutables del dominio."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal, InvalidOperation

from .exceptions import CurrencyMismatchError, InvalidCardNumberError

_TWO_PLACES = Decimal("0.01")


@dataclass(frozen=True)
class Money:
    """Monto monetario no negativo con moneda.

    Inmutable. Las operaciones devuelven nuevas instancias y exigen
    que la moneda coincida.
    """

    amount: Decimal
    currency: str = "USD"

    def __post_init__(self) -> None:
        if not isinstance(self.amount, Decimal):
            try:
                object.__setattr__(self, "amount", Decimal(str(self.amount)))
            except (InvalidOperation, ValueError) as exc:
                raise ValueError(f"monto invalido: {self.amount!r}") from exc
        if self.amount < 0:
            raise ValueError("Money no puede ser negativo")
        if not self.currency or not self.currency.strip():
            raise ValueError("la moneda no puede estar vacia")
        object.__setattr__(self, "amount", self.amount.quantize(_TWO_PLACES))
        object.__setattr__(self, "currency", self.currency.upper())

    @classmethod
    def zero(cls, currency: str = "USD") -> "Money":
        return cls(Decimal("0"), currency)

    def _check_currency(self, other: "Money") -> None:
        if self.currency != other.currency:
            raise CurrencyMismatchError(f"{self.currency} != {other.currency}")

    def add(self, other: "Money") -> "Money":
        self._check_currency(other)
        return Money(self.amount + other.amount, self.currency)

    def multiply(self, factor) -> "Money":
        return Money(self.amount * Decimal(str(factor)), self.currency)

    def __str__(self) -> str:
        return f"{self.amount} {self.currency}"


@dataclass(frozen=True)
class CardNumber:
    """Numero de tarjeta de 13 a 19 digitos. Se almacena completo pero
    su representacion publica esta enmascarada."""

    value: str

    def __post_init__(self) -> None:
        if self.value is None:
            raise InvalidCardNumberError("numero de tarjeta nulo")
        digits = self.value.replace(" ", "").replace("-", "")
        if not digits.isdigit():
            raise InvalidCardNumberError("la tarjeta debe contener solo digitos")
        if not (13 <= len(digits) <= 19):
            raise InvalidCardNumberError(
                "la tarjeta debe tener entre 13 y 19 digitos"
            )
        object.__setattr__(self, "value", digits)

    @property
    def masked(self) -> str:
        """Enmascara todo menos los ultimos 4 digitos."""
        return "*" * (len(self.value) - 4) + self.value[-4:]

    def __str__(self) -> str:
        return self.masked
