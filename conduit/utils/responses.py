class PhabricatorAPIError(Exception):
    """Exception raised for Phabricator API errors."""

    def __init__(
        self,
        message: str,
        error_code: str | None = None,
        error_info: str | None = None,
    ):
        self.error_code = error_code
        self.error_info = error_info
        super().__init__(message)
