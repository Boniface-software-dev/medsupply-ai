class NotFoundError(Exception):
    """A referenced record does not exist. Mapped to HTTP 404."""


class BusinessRuleError(Exception):
    """An operation would break a business rule, such as stock going negative. Mapped to HTTP 409."""
