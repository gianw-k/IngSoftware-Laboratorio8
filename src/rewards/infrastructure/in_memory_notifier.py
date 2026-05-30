"""Publicador de notificaciones en memoria (registra en una lista)."""

from __future__ import annotations

from ..application.dto import RewardNotification
from ..application.ports import NotificationPublisher


class InMemoryNotificationPublisher(NotificationPublisher):
    """Guarda las notificaciones publicadas; util para demo y pruebas."""

    def __init__(self) -> None:
        self.published: list[RewardNotification] = []

    def publish(self, notification: RewardNotification) -> None:
        self.published.append(notification)
