"""Punto de entrada del CONSUMIDOR (microservicio de recompensas).

Escucha el broker y ejecuta :class:`ProcessTransaction` por cada mensaje.
Uso: ``python -m rewards.consumer_main``
"""

from __future__ import annotations

from .application.process_transaction import ProcessTransaction
from .domain.reward_policy import RewardPolicy
from .infrastructure.config import BrokerConfig
from .infrastructure.in_memory_notifier import InMemoryNotificationPublisher
from .infrastructure.in_memory_repository import InMemoryRewardAccountRepository
from .infrastructure.rabbitmq_consumer import RabbitMQConsumer


def build_consumer(config: BrokerConfig | None = None) -> RabbitMQConsumer:
    config = config or BrokerConfig.from_env()
    processor = ProcessTransaction(
        repository=InMemoryRewardAccountRepository(),
        policy=RewardPolicy(),
        notifier=InMemoryNotificationPublisher(),
    )
    return RabbitMQConsumer(config, processor)


def main() -> int:  # pragma: no cover - bucle bloqueante con broker real
    consumer = build_consumer()
    print("microservicio de recompensas escuchando...")
    consumer.start()
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
