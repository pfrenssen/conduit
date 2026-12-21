from typing import Any

from conduit.client.base import BasePhabricatorClient
from conduit.utils import build_search_params, build_transaction_params


class DiffusionClient(BasePhabricatorClient):
    def search_repositories(
        self, constraints: dict[str, Any] | None = None, limit: int = 100
    ) -> dict[str, Any]:
        """
        Read information about repositories.

        Args:
            constraints: Search constraints
            limit: Maximum number of results to return

        Returns:
            Repository search results
        """
        params = build_search_params(
            constraints=constraints,
            limit=limit,
        )
        return self._make_request("diffusion.repository.search", params)

    def create_repository(
        self,
        name: str,
        vcs_type: str = "git",
        callsign: str | None = None,
        description: str | None = None,
    ) -> dict[str, Any]:
        """
        Create a new repository.

        Args:
            name: Repository name
            vcs_type: Version control system type (git, hg, svn)
            callsign: Repository callsign
            description: Repository description

        Returns:
            Created repository data
        """
        transactions = [
            {"type": "name", "value": name},
            {"type": "vcs", "value": vcs_type},
            {"type": "status", "value": "active"},
        ]

        if callsign:
            transactions.append({"type": "callsign", "value": callsign})
        if description:
            transactions.append({"type": "description", "value": description})

        params = build_transaction_params(transactions=transactions)
        return self._make_request("diffusion.repository.edit", params)

    def search_commits(
        self, constraints: dict[str, Any] | None = None, limit: int = 100
    ) -> dict[str, Any]:
        """
        Read information about commits.

        Args:
            constraints: Search constraints
            limit: Maximum number of results to return

        Returns:
            Commit search results
        """
        params = build_search_params(
            constraints=constraints,
            limit=limit,
        )
        return self._make_request("diffusion.commit.search", params)

    def browse_query(
        self,
        repository: str,
        path: str | None = None,
        commit: str | None = None,
    ) -> dict[str, Any]:
        """
        File(s) information for a repository at an (optional) path and commit.

        Args:
            repository: Repository identifier (PHID, callsign, or short name)
            path: Path to browse
            commit: Commit identifier

        Returns:
            Browse results
        """
        params = {"repository": repository}
        if path:
            params["path"] = path
        if commit:
            params["commit"] = commit

        return self._make_request("diffusion.browsequery", params)

    def file_content_query(
        self, repository: str, path: str, commit: str | None = None
    ) -> dict[str, Any]:
        """
        Retrieve file content from a repository.

        Args:
            repository: Repository identifier
            path: File path
            commit: Commit identifier

        Returns:
            File content data
        """
        params = {"repository": repository, "path": path}
        if commit:
            params["commit"] = commit

        return self._make_request("diffusion.filecontentquery", params)

    def history_query(
        self,
        repository: str,
        path: str | None = None,
        commit: str | None = None,
        limit: int = 100,
    ) -> dict[str, Any]:
        """
        Returns history information for a repository at a specific commit and path.

        Args:
            repository: Repository identifier
            path: Path to get history for
            commit: Commit identifier
            limit: Maximum number of results

        Returns:
            History data
        """
        params = {"repository": repository, "limit": limit}
        if path:
            params["path"] = path
        if commit:
            params["commit"] = commit

        return self._make_request("diffusion.historyquery", params)

    def branch_query(self, repository: str) -> dict[str, Any]:
        """
        Determine what branches exist for a repository.

        Args:
            repository: Repository identifier

        Returns:
            Branch information
        """
        params = {"repository": repository}
        return self._make_request("diffusion.branchquery", params)
