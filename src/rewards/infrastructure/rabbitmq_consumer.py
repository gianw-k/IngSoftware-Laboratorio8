"""Adaptador de entrada: consume transacciones de RabbitMQ y las procesa.

``pika`` queda confinado a la infraestructura.
"""

from __future__ import annotations

import pika

from ..application.process_transaction import ProcessTransaction
from .config import BrokerConfig
from .serialization import deserialize


class RabbitMQConsumer:
    """Conecta RabbitMQ con el caso de uso :class:`ProcessTransaction`."""

    def __init__(
        self,
        config: BrokerConfig,
        processor: ProcessTransaction,
        connection_factory=None,
    ) -> None:
        self._config = config
        self._processor = processor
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

    def handle_message(self, body: bytes) -> None:
        """Deserializa el cuerpo y ejecuta el caso de uso. Aislado para pruebas."""
        message = deserialize(body)
        self._processor.handle(message)

    def start(self) -> None:  # pragma: no cover - bucle bloqueante con broker real
        connection = self._connection_factory()
        channel = connection.channel()
        channel.queue_declare(queue=self._config.queue, durable=True)

        def _callback(ch, method, _properties, body):
            self.handle_message(body)
            ch.basic_ack(delivery_tag=method.delivery_tag)

        channel.basic_qos(prefetch_count=1)
        channel.basic_consume(
            queue=self._config.queue, on_message_callback=_callback
        )
        channel.start_consuming()
