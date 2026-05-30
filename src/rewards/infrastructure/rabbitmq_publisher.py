"""Adaptador de salida: publica transacciones en RabbitMQ con pika.

``pika`` queda confinado a la infraestructura.
"""

from __future__ import annotations

import pika

from ..application.dto import TransactionMessage
from ..application.ports import TransactionPublisher
from .config import BrokerConfig
from .serialization import serialize


class RabbitMQTransactionPublisher(TransactionPublisher):
    """Implementa :class:`TransactionPublisher` sobre RabbitMQ."""

    def __init__(self, config: BrokerConfig, connection_factory=None) -> None:
        self._config = config
        self._connection_factory = connection_factory or self._default_factory

    def _default_factory(self):  # pragma: no cover - requiere broker real
        credentials = pika.PlainCredentials(
            self._config.username, self._config.password
        )
        params = pika.ConnectionParameters(
            host=self._config.host,
            port=self._config.port,
            virtual_host=self._config.vhost,
            credentials=credentials,
        )
        return pika.BlockingConnection(params)

    def publish(self, message: TransactionMessage) -> None:
        connection = self._connection_factory()
        try:
            channel = connection.channel()
            channel.queue_declare(queue=self._config.queue, durable=True)
            channel.basic_publish(
                exchange="",
                routing_key=self._config.queue,
                body=serialize(message),
                properties=pika.BasicProperties(delivery_mode=2),
            )
        finally:
            connection.close()
