"""Punto de entrada del PRODUCTOR (lado restaurante).

Registra una cena y publica la transaccion al broker.
Uso: ``python -m rewards.producer_main <monto> <tarjeta> <codigo_restaurante>``
"""

from __future__ import annotations

import sys
from datetime import datetime, timezone

from .application.dto import TransactionMessage
from .infrastructure.config import BrokerConfig
from .infrastructure.rabbitmq_publisher import RabbitMQTransactionPublisher


def build_message(amount: str, card: str, restaurant: str) -> TransactionMessage:
    return TransactionMessage(
        amount=amount,
        card_number=card,
        restaurant_code=restaurant,
        occurred_at=datetime.now(timezone.utc).isoformat(),
    )


def main(argv: list[str] | None = None) -> int:
    argv = argv if argv is not None else sys.argv[1:]
    if len(argv) != 3:
        print("uso: producer_main <monto> <tarjeta> <codigo_restaurante>")
        return 1
    message = build_message(argv[0], argv[1], argv[2])
    publisher = RabbitMQTransactionPublisher(BrokerConfig.from_env())
    publisher.publish(message)
    print(f"transaccion publicada: {message.restaurant_code} / {message.amount}")
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
