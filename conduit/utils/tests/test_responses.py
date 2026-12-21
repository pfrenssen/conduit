"""Tests for response utilities."""

from conduit.utils.responses import PhabricatorAPIError


class TestPhabricatorAPIError:
    """Test PhabricatorAPIError exception."""

    def test_phabricator_api_error_basic(self):
        """Test basic PhabricatorAPIError creation."""
        error = PhabricatorAPIError("Test error message")

        assert str(error) == "Test error message"
        assert error.error_code is None
        assert error.error_info is None

    def test_phabricator_api_error_with_code(self):
        """Test PhabricatorAPIError with error code."""
        error = PhabricatorAPIError(
            "Test error", error_code="ERR-123", error_info="Detailed error info"
        )

        assert str(error) == "Test error"
        assert error.error_code == "ERR-123"
        assert error.error_info == "Detailed error info"

    def test_phabricator_api_error_inheritance(self):
        """Test that PhabricatorAPIError inherits from Exception."""
        error = PhabricatorAPIError("Test")

        assert isinstance(error, Exception)
        assert isinstance(error, PhabricatorAPIError)
