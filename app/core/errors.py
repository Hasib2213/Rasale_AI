class AIServiceError(Exception):
    """Base exception for predictable AI service errors."""


class ProviderNotConfiguredError(AIServiceError):
    pass


class InvalidImageError(AIServiceError):
    pass


class ProviderResponseError(AIServiceError):
    pass
