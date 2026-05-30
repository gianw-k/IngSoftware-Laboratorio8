"""Errores del dominio. Todos heredan de :class:`DomainError`."""


class DomainError(Exception):
    """Error base de la capa de dominio."""


class InvalidTransactionError(DomainError):
    """Una transaccion viola una regla de negocio (monto, codigo, fecha)."""


class InvalidCardNumberError(DomainError):
    """El numero de tarjeta no cumple el formato esperado."""


class CurrencyMismatchError(DomainError):
    """Se intento operar con dos montos de monedas distintas."""
