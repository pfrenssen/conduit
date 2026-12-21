from typing import Any

from conduit.client.base import BasePhabricatorClient
from conduit.utils import (
    build_search_params,
    build_transaction_params,
)


class DifferentialClient(BasePhabricatorClient):
    def search_revisions(
        self,
        query_key: str | None = None,
        constraints: dict[str, Any] | None = None,
        attachments: dict[str, bool] | None = None,
        order: str | None = None,
        before: str | None = None,
        after: str | None = None,
        limit: int = 100,
    ) -> dict[str, Any]:
        """
        Search for Differential revisions using the modern search API.

        Args:
            query_key: Builtin query key (e.g., "active", "all", "authored", "active-drafts", etc.)
            constraints: Search constraints (e.g., {'ids': [123], 'authorPHIDs': ['PHID-...'], 'statuses': ['accepted']})
            attachments: Additional data to include in results
            order: Result ordering (builtin key or custom column list)
            before: Cursor for previous page
            after: Cursor for next page
            limit: Maximum number of results to return (default: 100)

        Returns:
            Search results with revision data, cursor info, and attachments
        """
        params = build_search_params(
            query_key=query_key,
            constraints=constraints,
            attachments=attachments,
            order=order,
            before=before,
            after=after,
            limit=limit,
        )
        return self._make_request("differential.revision.search", params)

    def edit_revision(
        self, transactions: list[dict[str, Any]], object_identifier: str | None = None
    ) -> dict[str, Any]:
        """
        Apply transactions to create or update a revision.

        Args:
            transactions: List of transaction objects
            object_identifier: Existing revision identifier to update

        Returns:
            Revision data
        """
        params = build_transaction_params(
            transactions=transactions,
            object_identifier=object_identifier,
        )
        return self._make_request("differential.revision.edit", params)

    def search_diffs(
        self,
        query_key: str | None = None,
        constraints: dict[str, Any] | None = None,
        attachments: dict[str, bool] | None = None,
        order: str | None = None,
        before: str | None = None,
        after: str | None = None,
        limit: int = 100,
    ) -> dict[str, Any]:
        """
        Search for Differential diffs using the modern search API.

        Args:
            query_key: Builtin query key ("all")
            constraints: Search constraints (e.g., {'ids': [123], 'phids': ['PHID-...'], 'revisionPHIDs': ['PHID-...']})
            attachments: Additional data to include in results (e.g., {'commits': True})
            order: Result ordering ("newest", "oldest" or custom column list)
            before: Cursor for previous page
            after: Cursor for next page
            limit: Maximum number of results to return (default: 100)

        Returns:
            Search results with diff data, cursor info, and attachments
        """
        params = build_search_params(
            query_key=query_key,
            constraints=constraints,
            attachments=attachments,
            order=order,
            before=before,
            after=after,
            limit=limit,
        )
        return self._make_request("differential.diff.search", params)

    def create_raw_diff(
        self, diff: str, repository_phid: str | None = None
    ) -> dict[str, Any]:
        """
        Create a new Differential diff from a raw diff source.

        Args:
            diff: Raw diff content
            repository_phid: Repository PHID

        Returns:
            Created diff data
        """
        params = {"diff": diff}
        if repository_phid:
            params["repositoryPHID"] = repository_phid

        return self._make_request("differential.createrawdiff", params)

    def get_raw_diff(self, diff_id: int) -> str:
        """
        Retrieve a raw diff.

        Args:
            diff_id: Diff ID

        Returns:
            Raw diff content
        """
        result = self._make_request("differential.getrawdiff", {"diffID": diff_id})
        return result

    def get_commit_message(self, revision_id: int | None = None) -> dict[str, Any]:
        """
        Retrieve Differential commit messages or message templates.

        Args:
            revision_id: Revision ID

        Returns:
            Commit message information
        """
        params = {}
        if revision_id:
            params["revision_id"] = revision_id

        return self._make_request("differential.getcommitmessage", params)
