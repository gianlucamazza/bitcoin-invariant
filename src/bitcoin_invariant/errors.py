"""Explicit validation errors. Every rejection carries a stable machine-readable code."""

from __future__ import annotations


class ValidationError(Exception):
    """Base class for all validation failures."""

    code: str = "invalid"

    def __init__(self, detail: str = "") -> None:
        super().__init__(f"{self.code}: {detail}" if detail else self.code)
        self.detail = detail


class MissingInput(ValidationError):
    code = "missing-input"


class DuplicateInput(ValidationError):
    code = "duplicate-input"


class LimitExceeded(ValidationError):
    code = "limit-exceeded"


class AmountOutOfRange(ValidationError):
    code = "amount-out-of-range"


class MoneyImbalance(ValidationError):
    code = "money-imbalance"


class ResourceImbalance(ValidationError):
    code = "resource-imbalance"


class UnauthorizedIssuance(ValidationError):
    code = "unauthorized-issuance"


class Unauthorized(ValidationError):
    code = "unauthorized-spend"


class AttenuationViolation(ValidationError):
    code = "attenuation-violation"


class NonMonotoneEpoch(ValidationError):
    code = "non-monotone-epoch"


class RateOverdraw(ValidationError):
    code = "rate-overdraw"


class MalformedGenesis(ValidationError):
    code = "malformed-genesis"
