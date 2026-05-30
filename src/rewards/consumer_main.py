"""Punto de entrada del CONSUMIDOR (microservicio de recompensas).

Escucha el broker y ejecuta :class:`ProcessTransaction` por cada mensaje.
Uso: ``python src/rewards/consumer_main.py``
"""

from __future__ import annotations

import os
import sys

# Permite ejecutar este archivo como script directo: agrega src/ al path.
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from rewards.application.process_transaction import ProcessTransaction
from rewards.domain.reward_policy import RewardPolicy
from rewards.infrastructure.config import BrokerConfig
from rewards.infrastructure.in_memory_notifier import InMemoryNotificationPublisher
from rewards.infrastructure.in_memory_repository import InMemoryRewardAccountRepository
from rewards.infrastructure.rabbitmq_consumer import RabbitMQConsumer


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
