"""Caso de uso principal: procesar una transaccion y acreditar recompensa."""

from __future__ import annotations

from ..domain.entities import RewardAccount
from ..domain.reward_policy import RewardPolicy
from .dto import RewardNotification, TransactionMessage
from .ports import NotificationPublisher, RewardAccountRepository


class ProcessTransaction:
    """Orquesta el flujo: mensaje -> recompensa -> cuenta -> notificacion."""

    def __init__(
        self,
        repository: RewardAccountRepository,
        policy: RewardPolicy | None = None,
        notifier: NotificationPublisher | None = None,
    ) -> None:
        self._repository = repository
        self._policy = policy or RewardPolicy()
        self._notifier = notifier

    def handle(self, message: TransactionMessage) -> RewardNotification:
        transaction = message.to_domain()
        reward = self._policy.calculate(transaction)

        account = self._repository.get(transaction.card.value)
        if account is None:
            account = RewardAccount(card=transaction.card)

        account.apply(reward)
        self._repository.save(account)

        notification = RewardNotification.from_account(
            account, reward.points, reward.cashback
        )
        if self._notifier is not None:
            self._notifier.publish(notification)
        return notification
