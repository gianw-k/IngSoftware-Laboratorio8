"""Pruebas de los adaptores RabbitMQ con pika simulado (sin broker real)."""

from unittest.mock import MagicMock

from rewards.application.dto import TransactionMessage
from rewards.application.process_transaction import ProcessTransaction
from rewards.infrastructure.config import BrokerConfig
from rewards.infrastructure.in_memory_repository import (
    InMemoryRewardAccountRepository,
)
from rewards.infrastructure.rabbitmq_consumer import RabbitMQConsumer
from rewards.infrastructure.rabbitmq_publisher import (
    RabbitMQTransactionPublisher,
)
from rewards.infrastructure.serialization import serialize


def _message():
    return TransactionMessage(
        amount="20.00",
        card_number="4111111111111111",
        restaurant_code="R-001",
        occurred_at="2026-05-30T12:00:00+00:00",
    )


def _config(queue="transactions"):
    return BrokerConfig(
        host="localhost",
        port=5672,
        vhost="/",
        username="user",
        password="pass",
        queue=queue,
    )


def test_publisher_publishes_and_closes():
    connection = MagicMock()
    channel = connection.channel.return_value
    publisher = RabbitMQTransactionPublisher(
        _config("transactions"),
        connection_factory=lambda: connection,
    )

    publisher.publish(_message())

    channel.queue_declare.assert_called_once()
    channel.basic_publish.assert_called_once()
    _, kwargs = channel.basic_publish.call_args
    assert kwargs["routing_key"] == "transactions"
    assert kwargs["body"] == serialize(_message())
    connection.close.assert_called_once()


def test_consumer_handle_message_runs_use_case():
    repo = InMemoryRewardAccountRepository()
    processor = ProcessTransaction(repo)
    consumer = RabbitMQConsumer(
        _config(),
        processor,
        connection_factory=lambda: MagicMock(),
    )

    consumer.handle_message(serialize(_message()))

    assert repo.get("4111111111111111").points == 20
