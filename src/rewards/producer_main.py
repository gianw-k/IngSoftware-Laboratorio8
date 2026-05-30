"""Punto de entrada del PRODUCTOR (lado restaurante).

Registra una cena y publica la transaccion al broker.
Uso: ``python src/rewards/producer_main.py <monto> <tarjeta> <codigo_restaurante>``
"""

from __future__ import annotations

import os
import sys
from datetime import datetime, timezone

# Permite ejecutar este archivo como script directo: agrega src/ al path.
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from rewards.application.dto import TransactionMessage
from rewards.domain.exceptions import DomainError
from rewards.infrastructure.config import BrokerConfig
from rewards.infrastructure.rabbitmq_publisher import RabbitMQTransactionPublisher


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
        print("uso: producer_main.py <monto> <tarjeta> <codigo_restaurante>")
        return 1
    message = build_message(argv[0], argv[1], argv[2])

    # Validar antes de publicar: datos invalidos no deben entrar a la cola.
    try:
        message.to_domain()
    except (DomainError, ValueError) as exc:
        print(f"transaccion rechazada (datos invalidos): {exc}")
        return 1

    publisher = RabbitMQTransactionPublisher(BrokerConfig.from_env())
    publisher.publish(message)
    print(f"transaccion publicada: {message.restaurant_code} / {message.amount}")
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
