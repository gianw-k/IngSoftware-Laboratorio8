"""Serializacion JSON del borde de mensajeria <-> :class:`TransactionMessage`."""

from __future__ import annotations

import json
from dataclasses import asdict

from ..application.dto import TransactionMessage


def serialize(message: TransactionMessage) -> bytes:
    """Convierte un mensaje a bytes JSON (UTF-8)."""
    return json.dumps(asdict(message)).encode("utf-8")


def deserialize(payload: bytes) -> TransactionMessage:
    """Reconstruye un mensaje desde bytes JSON. Valida campos requeridos."""
    data = json.loads(payload.decode("utf-8"))
    required = {"amount", "card_number", "restaurant_code", "occurred_at"}
    missing = required - data.keys()
    if missing:
        raise ValueError(f"campos faltantes en el mensaje: {sorted(missing)}")
    return TransactionMessage(
        amount=str(data["amount"]),
        card_number=str(data["card_number"]),
        restaurant_code=str(data["restaurant_code"]),
        occurred_at=str(data["occurred_at"]),
        currency=str(data.get("currency", "USD")),
    )
