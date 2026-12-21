from typing import Any

from conduit.client.base import BasePhabricatorClient


class FileClient(BasePhabricatorClient):
    def download_file(self, file_phid: str) -> dict[str, Any]:
        """
        Download a file from the server.

        Args:
            file_phid: File PHID

        Returns:
            File data
        """
        return self._make_request("file.download", {"phid": file_phid})
