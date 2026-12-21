"""Tests for the error handling of the tools."""

from conduit.tools.handlers import _get_error_details, handle_api_errors
from conduit.utils import ErrorCode, PhabricatorAPIError


class TestHandleApiErrors:
    """Test the handle_api_errors decorator."""

    def test_result_is_wrapped(self):
        """A result without a "success" key is wrapped in a success response."""
        result = handle_api_errors(lambda: {"data": "success"})()

        assert result == {"success": True, "result": {"data": "success"}}

    def test_exception_becomes_error_response(self):
        """An exception becomes a structured error response."""

        @handle_api_errors
        def fail():
            raise ValueError("Test error")

        result = fail()

        assert result["success"] is False
        assert result["error"] == "Parameter validation failed: Test error"
        assert result["error_code"] == "VALIDATION_ERROR"


class TestGetErrorDetails:
    """Test the _get_error_details function."""

    def test_network_error(self):
        """A connection error suggests to check the network."""
        details = _get_error_details(ConnectionError("Network failed"))

        assert details["error_code"] == ErrorCode.NETWORK_ERROR.value
        assert "Check your network" in details["suggestion"]

    def test_validation_error(self):
        """A value error suggests to provide valid parameters."""
        details = _get_error_details(ValueError("Invalid parameter"))

        assert details["error_code"] == ErrorCode.VALIDATION_ERROR.value
        assert "valid parameters" in details["suggestion"]

    def test_unknown_api_error_code(self):
        """An API error code that conduit does not know is an unknown error."""
        details = _get_error_details(
            PhabricatorAPIError("Test error", error_code="ERR-CONDUIT-CORE")
        )

        assert details["error_code"] == ErrorCode.UNKNOWN_ERROR.value
