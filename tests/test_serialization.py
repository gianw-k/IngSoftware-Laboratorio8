import json

import pytest

from rewards.application.dto import TransactionMessage
from rewards.infrastructure.serialization import deserialize, serialize


def _message():
    return TransactionMessage(
        amount="42.00",
        card_number="4111111111111111",
        restaurant_code="R-001",
        occurred_at="2026-05-30T12:00:00+00:00",
    )


def test_round_trip():
    payload = serialize(_message())
    assert isinstance(payload, bytes)
    restored = deserialize(payload)
    assert restored == _message()


def test_deserialize_missing_fields_raises():
    payload = json.dumps({"amount": "10"}).encode("utf-8")
    with pytest.raises(ValueError):
        deserialize(payload)


def test_deserialize_defaults_currency():
    payload = json.dumps(
        {
            "amount": "10",
            "card_number": "4111111111111111",
            "restaurant_code": "R",
            "occurred_at": "2026-05-30T12:00:00+00:00",
        }
    ).encode("utf-8")
    assert deserialize(payload).currency == "USD"
