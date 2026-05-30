"""Puertos (interfaces) de la capa de aplicacion.

La aplicacion depende solo de estas abstracciones; la infraestructura
las implementa (inversion de dependencias).
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from ..domain.entities import RewardAccount
from .dto import RewardNotification, TransactionMessage


class RewardAccountRepository(ABC):
    """Persistencia de cuentas de recompensas."""

    @abstractmethod
    def get(self, account_id: str) -> RewardAccount | None:
        ...

    @abstractmethod
    def save(self, account: RewardAccount) -> None:
        ...


class NotificationPublisher(ABC):
    """Publica notificaciones de recompensa (email/SMS/app)."""

    @abstractmethod
    def publish(self, notification: RewardNotification) -> None:
        ...


class TransactionPublisher(ABC):
    """Publica transacciones hacia el broker (lado restaurante)."""

    @abstractmethod
    def publish(self, message: TransactionMessage) -> None:
        ...
