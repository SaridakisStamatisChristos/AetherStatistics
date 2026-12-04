class AetherStatsError(Exception):
    def __init__(self, code: str, message: str, *, field=None, context=None, recoverable=True):
        super().__init__(message)
        self.code = code
        self.field = field
        self.context = context or {}
        self.recoverable = recoverable

    def to_dict(self):
        return {"error": {"code": self.code, "message": str(self), "field": self.field,
                          "details": self.context}}


def require(condition, message, code="INVALID_PARAMETER", field=None):
    if not condition:
        raise AetherStatsError(code, message, field=field)
