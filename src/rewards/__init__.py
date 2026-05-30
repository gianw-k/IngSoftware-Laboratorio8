"""Sistema de recompensas dirigido por eventos (programa de lealtad de restaurante).

Arquitectura Hexagonal / Clean:
    domain         -> reglas de negocio puras (sin dependencias externas)
    application    -> casos de uso + puertos (ABCs)
    infrastructure -> adaptadores (RabbitMQ, serializacion, repos en memoria)
"""

__all__ = ["domain", "application", "infrastructure"]
__version__ = "1.0.0"
