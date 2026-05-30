import pytest

from rewards.infrastructure.config import BrokerConfig, MissingConfigError


def _full_env():
    return {
        "RABBITMQ_HOST": "broker.example.test",
        "RABBITMQ_PORT": "5672",
        "RABBITMQ_VHOST": "/",
        "RABBITMQ_USER": "test-user",
        "RABBITMQ_PASS": "test-pass",
        "RABBITMQ_QUEUE": "test-queue",
    }


def test_reads_all_from_env():
    cfg = BrokerConfig.from_env(_full_env())
    assert cfg.host == "broker.example.test"
    assert cfg.port == 5672
    assert cfg.vhost == "/"
    assert cfg.username == "test-user"
    assert cfg.password == "test-pass"
    assert cfg.queue == "test-queue"


def test_missing_variable_raises():
    env = _full_env()
    del env["RABBITMQ_USER"]
    with pytest.raises(MissingConfigError):
        BrokerConfig.from_env(env)


def test_empty_variable_raises():
    env = _full_env()
    env["RABBITMQ_PASS"] = ""
    with pytest.raises(MissingConfigError):
        BrokerConfig.from_env(env)
