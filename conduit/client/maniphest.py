from typing import Any

from conduit.client.base import BasePhabricatorClient
from conduit.client.types import (
    PHID,
    ManiphestSearchAttachments,
    ManiphestSearchConstraints,
    ManiphestSearchResults,
    ManiphestTaskInfo,
    ManiphestTaskTransaction,
)
from conduit.utils import (
    build_search_params,
    build_transaction_params,
)


class ManiphestClient(BasePhabricatorClient):
    def search_tasks(
        self,
        query_key: str | None = None,
        constraints: ManiphestSearchConstraints | None = None,
        attachments: ManiphestSearchAttachments | None = None,
        order: str | list[str] | None = None,
        before: str | None = None,
        after: str | None = None,
        limit: int = 100,
    ) -> ManiphestSearchResults:
        """
        Search for Maniphest tasks using the modern search API.

        Args:
            query_key: Builtin query key ("assigned", "authored", "subscribed", "open", "all")
            constraints: Search constraints (e.g., {'statuses': ['open']})
            attachments: Additional data to include in results
            order: Result ordering (builtin key or list of columns)
            before: Cursor for previous page
            after: Cursor for next page
            limit: Maximum number of results to return (default: 100)

        Returns:
            Search results with task data, cursor info, and attachments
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
        return self._make_request("maniphest.search", params)

    def get_task(self, task_id: int) -> ManiphestTaskInfo:
        """
        Get a specific task by ID.

        Args:
            task_id: Task ID to retrieve

        Returns:
            Task data
        """
        params = {"task_id": task_id}

        return self._make_request("maniphest.info", params)

    def edit_task(
        self,
        object_identifier: int | PHID | str | None = None,
        transactions: list[ManiphestTaskTransaction] | None = None,
    ) -> dict[str, Any]:
        """
        Create a new task or edit an existing one using the maniphest.edit endpoint.

        Args:
            object_identifier: Optional task ID, PHID, or object name to edit.
                             If None, creates a new task.
            transactions: List of transaction objects to apply

        Returns:
            Task data (created or updated)
        """
        params = {}

        if object_identifier is not None:
            params["objectIdentifier"] = object_identifier

        if transactions:
            params = build_transaction_params(
                transactions=transactions,
                object_identifier=object_identifier,
            )

        return self._make_request("maniphest.edit", params)

    def search_task_transactions(
        self,
        task_phid: str,
        limit: int = 100,
    ) -> dict[str, Any]:
        """
        Search for transactions and comments for a specific task using modern API.

        Args:
            task_phid: PHID of the task to get transactions for
            limit: Maximum number of transactions to return

        Returns:
            Search results with transaction data
        """
        params = {
            "objectIdentifier": task_phid,
            "limit": limit,
        }
        return self._make_request("transaction.search", params)

    @staticmethod
    def create_column_transaction(
        column_phid: PHID,
        before_phid: PHID | None = None,
        after_phid: PHID | None = None,
    ) -> ManiphestTaskTransaction:
        """
        Create a transaction to move task to a workboard column.

        The Phabricator API expects a list of column PHIDs for simple moves. When
        positioning hints are provided, it accepts a list containing a single map
        with optional `beforePHID`/`afterPHID` keys.
        """
        if not before_phid and not after_phid:
            return {"type": "column", "value": [column_phid]}

        column_position: dict[str, PHID] = {"columnPHID": column_phid}

        if before_phid:
            column_position["beforePHID"] = before_phid
        if after_phid:
            column_position["afterPHID"] = after_phid

        return {"type": "column", "value": [column_position]}

    # Helper methods for common search operations

    def search_assigned_tasks(
        self, attachments: ManiphestSearchAttachments | None = None, limit: int = 100
    ) -> ManiphestSearchResults:
        """
        Search for tasks assigned to the current user.

        Args:
            attachments: Additional data to include in results
            limit: Maximum number of results to return

        Returns:
            Search results with assigned tasks
        """
        return self.search_tasks(
            query_key="assigned", attachments=attachments, limit=limit
        )

    def search_authored_tasks(
        self, attachments: ManiphestSearchAttachments | None = None, limit: int = 100
    ) -> ManiphestSearchResults:
        """
        Search for tasks authored by the current user.

        Args:
            attachments: Additional data to include in results
            limit: Maximum number of results to return

        Returns:
            Search results with authored tasks
        """
        return self.search_tasks(
            query_key="authored", attachments=attachments, limit=limit
        )
