"""Tests for file client."""

from unittest.mock import Mock, patch

from conduit.client.file import FileClient


class TestFileClient:
    """Test FileClient methods."""

    def setup_method(self):
        """Set up test fixtures."""
        self.client = FileClient(
            api_url="http://test.example.com/api/",
            api_token="test_token",
            http_client=Mock(),
        )

    @patch("conduit.client.base.BasePhabricatorClient._make_request")
    def test_download_file_success(self, mock_request):
        """Test successful file download."""
        mock_request.return_value = {
            "data_base64": "ZmlsZSBjb250ZW50",  # base64 encoded "file content"
            "name": "test.txt",
        }

        result = self.client.download_file("PHID-FILE-1")

        mock_request.assert_called_once_with(
            "file.download",
            {
                "phid": "PHID-FILE-1",
            },
        )
        assert result["name"] == "test.txt"
