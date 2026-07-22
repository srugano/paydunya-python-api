class PaydunyaError(Exception):
    """Base exception for the PayDunya SDK."""


class APIError(PaydunyaError):
    """Raised when the PayDunya API returns a non-success response."""

    def __init__(self, response_code: str, message: str) -> None:
        self.response_code = response_code
        self.message = message
        super().__init__(f"[{response_code}] {message}")


class AuthenticationError(APIError):
    """Raised when API keys are missing or invalid (error code 1000 or 4000)."""


class DMPError(APIError):
    """Raised for DMP-specific API errors."""
