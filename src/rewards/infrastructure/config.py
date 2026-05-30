"""Configuracion del broker, leida del entorno (.env via python-dotenv).

El codigo no contiene valores: solo pide los nombres de las variables.
Los valores reales viven en un archivo ``.env`` (ignorado por git).
Si falta una variable obligatoria se lanza un error claro al iniciar.
"""

from __future__ import annotations

import os
from dataclasses import dataclass

try:  # python-dotenv es opcional; si falta, se usa solo el entorno del SO
    from dotenv import load_dotenv
except ImportError:  # pragma: no cover
    def load_dotenv(*_args, **_kwargs) -> bool:
        return False


class MissingConfigError(RuntimeError):
    """Falta una variable de entorno obligatoria para conectar al broker."""


@dataclass(frozen=True)
class BrokerConfig:
    """Parametros de conexion a RabbitMQ. Todos provienen del entorno."""

    host: str
    port: int
    vhost: str
    username: str
    password: str
    queue: str

    @classmethod
    def from_env(cls, env: dict | None = None) -> "BrokerConfig":
        """Construye la config desde el entorno.

        Si no se pasa ``env``, carga el ``.env`` y lee ``os.environ``.
        Lanza :class:`MissingConfigError` si falta una variable obligatoria.
        """
        if env is None:
            load_dotenv()
            env = os.environ
        return cls(
            host=_require(env, "RABBITMQ_HOST"),
            port=int(_require(env, "RABBITMQ_PORT")),
            vhost=_require(env, "RABBITMQ_VHOST"),
            username=_require(env, "RABBITMQ_USER"),
            password=_require(env, "RABBITMQ_PASS"),
            queue=_require(env, "RABBITMQ_QUEUE"),
        )


def _require(env: dict, key: str) -> str:
    value = env.get(key)
    if value is None or value == "":
        raise MissingConfigError(
            f"falta la variable de entorno {key} (definela en tu archivo .env)"
        )
    return value
