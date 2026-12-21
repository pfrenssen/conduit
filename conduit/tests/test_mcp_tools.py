#!/usr/bin/env python3
"""
Unit tests for MCP tools in main_tools.py

This module tests the MCP tool functions, particularly the modified
pha_diff_get and pha_diff_get_content methods.
"""

import base64
import time
import unittest
from unittest.mock import MagicMock, Mock, patch

from conduit.client.base import PhabricatorAPIError
from conduit.client.unified import PhabricatorClient
from conduit.conduit import PhabricatorConfig
from conduit.main_tools import register_tools


class TestMCPTools(unittest.TestCase):
    """Test MCP tool functions."""

    def setUp(self):
        """Set up test fixtures."""
        self.config = PhabricatorConfig(require_token=False)
        self.client = PhabricatorClient(self.config.url, self.config.token)

        # Create test data for testing
        self.test_revision_id = None
        self.test_diff_phids = []
        self._setup_test_data()

    def _setup_test_data(self):
        """Create test revision with multiple diffs for testing."""
        try:
            # Create first diff
            diff1_content = """diff --git a/mcp_tools_test.txt b/mcp_tools_test.txt
new file mode 100644
index 0000000..8b13789
--- /dev/null
+++ b/mcp_tools_test.txt
@@ -0,0 +1 @@
+# Initial version for MCP tools testing
"""

            diff1_result = self.client.differential.create_raw_diff(diff=diff1_content)
            diff1_phid = diff1_result.get("phid")
            self.test_diff_phids.append(diff1_phid)

            # Create revision with first diff
            revision_result = self.client.differential.edit_revision(
                transactions=[
                    {
                        "type": "title",
                        "value": f"MCP Tools Test Revision {int(time.time())}",
                    },
                    {
                        "type": "summary",
                        "value": "Test revision for MCP tools unit testing",
                    },
                    {"type": "testPlan", "value": "Verify MCP tools functionality"},
                    {"type": "update", "value": diff1_phid},
                ]
            )

            if "object" in revision_result:
                self.test_revision_id = revision_result["object"]["id"]
                revision_phid = revision_result["object"]["phid"]

                # Create second diff (update)
                time.sleep(1)  # Ensure different timestamp
                diff2_content = """diff --git a/mcp_tools_test.txt b/mcp_tools_test.txt
new file mode 100644
index 0000000..557db03
--- /dev/null
+++ b/mcp_tools_test.txt
@@ -0,0 +1 @@
+# Updated version for MCP tools testing
"""

                diff2_result = self.client.differential.create_raw_diff(
                    diff=diff2_content
                )
                diff2_phid = diff2_result.get("phid")
                self.test_diff_phids.append(diff2_phid)

                # Update revision with second diff
                self.client.differential.edit_revision(
                    transactions=[
                        {"type": "update", "value": diff2_phid},
                        {
                            "type": "comment",
                            "value": "Updated with second diff for testing",
                        },
                    ],
                    object_identifier=revision_phid,
                )

        except PhabricatorAPIError as e:
            print(f"Warning: Failed to create test data: {e}")

    def test_register_tools_function_exists(self):
        """Test that register_tools function exists and is callable."""
        self.assertTrue(callable(register_tools))

    def test_pha_diff_get_with_all_diffs(self):
        """Test pha_diff_get returns all diffs associated with a revision."""
        if not self.test_revision_id:
            self.skipTest("No test revision available")

        # Mock MCP instance
        mock_mcp = Mock()

        def get_client_func():
            return self.client

        # Register tools to get access to pha_diff_get
        register_tools(mock_mcp, get_client_func)

        # Get the registered pha_diff_get tool
        tool_calls = [
            call
            for call in mock_mcp.tool.call_args_list
            if call[1].get("name") == "pha_diff_get"
        ]

        if tool_calls:
            pha_diff_get_func = tool_calls[0][1]["func"]

            # Test the function
            result = pha_diff_get_func({"revision_id": f"D{self.test_revision_id}"})

            self.assertTrue(
                result.get("success"), f"pha_diff_get failed: {result.get('error')}"
            )
            self.assertIn("revision", result)

            revision = result["revision"]
            self.assertIn("all_diffs", revision)
            self.assertIsInstance(revision["all_diffs"], list)

            # Should have at least 2 diffs (initial + update)
            self.assertGreaterEqual(
                len(revision["all_diffs"]), 2, "Expected at least 2 diffs in all_diffs"
            )

            # Current diffPHID should be in all_diffs
            current_diff_phid = revision["fields"]["diffPHID"]
            found_current = any(
                diff["phid"] == current_diff_phid for diff in revision["all_diffs"]
            )
            self.assertTrue(found_current, "Current diffPHID not found in all_diffs")

            # All diffs should have required fields
            for diff in revision["all_diffs"]:
                self.assertIn("id", diff)
                self.assertIn("phid", diff)
                self.assertIsInstance(diff["id"], int)
                self.assertIsInstance(diff["phid"], str)
                self.assertTrue(diff["phid"].startswith("PHID-DIFF-"))

    def test_pha_diff_get_content_with_valid_phid(self):
        """Test pha_diff_get_content with valid PHID."""
        if not self.test_diff_phids:
            self.skipTest("No test diffs available")

        # Mock MCP instance
        mock_mcp = Mock()

        def get_client_func():
            return self.client

        # Register tools to get access to pha_diff_get_content
        register_tools(mock_mcp, get_client_func)

        # Get the registered pha_diff_get_content tool
        tool_calls = [
            call
            for call in mock_mcp.tool.call_args_list
            if call[1].get("name") == "pha_diff_get_content"
        ]

        if tool_calls:
            pha_diff_get_content_func = tool_calls[0][1]["func"]

            # Test with a valid PHID
            test_phid = self.test_diff_phids[0]
            result = pha_diff_get_content_func({"diff_phid": test_phid})

            self.assertTrue(
                result.get("success"),
                f"pha_diff_get_content failed: {result.get('error')}",
            )
            self.assertIn("diff_content", result)
            self.assertIsInstance(result["diff_content"], str)
            self.assertGreater(len(result["diff_content"]), 0)

    def test_pha_diff_get_content_error_handling(self):
        """Test pha_diff_get_content error handling."""
        # Mock MCP instance
        mock_mcp = Mock()

        def get_client_func():
            return self.client

        # Register tools to get access to pha_diff_get_content
        register_tools(mock_mcp, get_client_func)

        # Get the registered pha_diff_get_content tool
        tool_calls = [
            call
            for call in mock_mcp.tool.call_args_list
            if call[1].get("name") == "pha_diff_get_content"
        ]

        if tool_calls:
            pha_diff_get_content_func = tool_calls[0][1]["func"]

            # Test with invalid PHID format
            result = pha_diff_get_content_func({"diff_phid": "invalid_format"})
            self.assertFalse(result.get("success"))
            self.assertEqual(result.get("error_code"), "INVALID_PHID_FORMAT")
            self.assertIn("Invalid diff PHID format", result.get("error"))

            # Test with non-existent PHID
            result = pha_diff_get_content_func(
                {"diff_phid": "PHID-DIFF-nonexistent1234567890"}
            )
            self.assertFalse(result.get("success"))
            self.assertEqual(result.get("error_code"), "DIFF_NOT_FOUND")
            self.assertIn("Diff not found", result.get("error"))

    def test_pha_diff_get_error_handling(self):
        """Test pha_diff_get error handling."""
        # Mock MCP instance
        mock_mcp = Mock()

        def get_client_func():
            return self.client

        # Register tools to get access to pha_diff_get
        register_tools(mock_mcp, get_client_func)

        # Get the registered pha_diff_get tool
        tool_calls = [
            call
            for call in mock_mcp.tool.call_args_list
            if call[1].get("name") == "pha_diff_get"
        ]

        if tool_calls:
            pha_diff_get_func = tool_calls[0][1]["func"]

            # Test with non-existent revision
            result = pha_diff_get_func({"revision_id": "D99999"})
            self.assertFalse(result.get("success"))
            self.assertIn("not found", result.get("error"))

    def test_pha_diff_get_content_workflow_integration(self):
        """Test complete workflow: pha_diff_get -> pha_diff_get_content."""
        if not self.test_revision_id or not self.test_diff_phids:
            self.skipTest("No test data available")

        # Mock MCP instance
        mock_mcp = Mock()

        def get_client_func():
            return self.client

        # Register tools
        register_tools(mock_mcp, get_client_func)

        # Get both tools
        tool_calls = {
            call[1].get("name"): call[1]["func"]
            for call in mock_mcp.tool.call_args_list
            if call[1].get("name") in ["pha_diff_get", "pha_diff_get_content"]
        }

        if "pha_diff_get" in tool_calls and "pha_diff_get_content" in tool_calls:
            pha_diff_get_func = tool_calls["pha_diff_get"]
            pha_diff_get_content_func = tool_calls["pha_diff_get_content"]

            # Step 1: Get revision info
            rev_result = pha_diff_get_func({"revision_id": f"D{self.test_revision_id}"})
            self.assertTrue(rev_result.get("success"))

            # Step 2: Extract current diff PHID
            current_diff_phid = rev_result["revision"]["fields"]["diffPHID"]

            # Step 3: Get diff content using PHID
            content_result = pha_diff_get_content_func({"diff_phid": current_diff_phid})
            self.assertTrue(content_result.get("success"))
            self.assertIn("diff_content", content_result)

            # Step 4: Verify content is expected diff format
            diff_content = content_result["diff_content"]
            self.assertIn("diff --git", diff_content)

    def test_all_diffs_content_access(self):
        """Test that all diffs in all_diffs can be accessed via pha_diff_get_content."""
        if not self.test_revision_id:
            self.skipTest("No test revision available")

        # Mock MCP instance
        mock_mcp = Mock()

        def get_client_func():
            return self.client

        # Register tools
        register_tools(mock_mcp, get_client_func)

        # Get both tools
        tool_calls = {
            call[1].get("name"): call[1]["func"]
            for call in mock_mcp.tool.call_args_list
            if call[1].get("name") in ["pha_diff_get", "pha_diff_get_content"]
        }

        if "pha_diff_get" in tool_calls and "pha_diff_get_content" in tool_calls:
            pha_diff_get_func = tool_calls["pha_diff_get"]
            pha_diff_get_content_func = tool_calls["pha_diff_get_content"]

            # Get revision with all diffs
            rev_result = pha_diff_get_func({"revision_id": f"D{self.test_revision_id}"})
            self.assertTrue(rev_result.get("success"))

            all_diffs = rev_result["revision"]["all_diffs"]

            # Test that each diff can be accessed
            for diff in all_diffs:
                diff_phid = diff["phid"]
                content_result = pha_diff_get_content_func({"diff_phid": diff_phid})
                self.assertTrue(
                    content_result.get("success"),
                    f"Failed to get content for diff {diff_phid}",
                )
                self.assertIn("diff_content", content_result)


class TestMCPToolsMocked(unittest.TestCase):
    """Test MCP tools with mocked dependencies."""

    def setUp(self):
        """Set up test fixtures with mocks."""
        self.mock_mcp = Mock()
        self.mock_client = Mock()

    def test_tool_registration(self):
        """Test that tools are properly registered with expected signatures."""

        def get_client_func():
            return self.mock_client

        # An exception fails the test
        register_tools(self.mock_mcp, get_client_func)
        self.assertTrue(self.mock_mcp.tool.called)

    @patch("conduit.main_tools.handle_api_errors")
    def test_tool_decorators(self, mock_handle_errors):
        """Test that tools have proper decorators applied."""

        def get_client_func():
            return self.mock_client

        register_tools(self.mock_mcp, get_client_func)

        # Verify that handle_api_errors was called (tools were decorated)
        self.assertTrue(mock_handle_errors.called)


class TestTaskSearchAdvancedIncludeDescription(unittest.TestCase):
    """Unit tests for the include_description parameter of pha_task_search_advanced."""

    def setUp(self):
        self.mock_client = Mock()
        captured_tools = {}

        def fake_tool(*args, **kwargs):
            def decorator(func):
                captured_tools[func.__name__] = func
                return func

            return decorator

        mock_mcp = Mock()
        mock_mcp.tool = fake_tool
        register_tools(mock_mcp, lambda: self.mock_client)
        self.captured_tools = captured_tools

    def _get_func(self):
        func = self.captured_tools.get("pha_task_search_advanced")
        if func is None:
            self.fail("pha_task_search_advanced not registered")
        return func

    def _make_search_result(self, tasks):
        return {"data": tasks, "cursor": {"limit": 100, "after": None, "before": None}}

    def _make_task(self, task_id, name, description_raw="Some description text"):
        return {
            "id": task_id,
            "type": "TASK",
            "phid": f"PHID-TASK-{task_id:010d}",
            "fields": {
                "name": name,
                "status": {"value": "open", "name": "Open"},
                "priority": {"value": 50, "name": "Normal"},
                "description": {"raw": description_raw},
            },
        }

    def test_description_included_by_default(self):
        """Description is present when include_description is omitted."""
        self.mock_client.maniphest.search_tasks.return_value = self._make_search_result(
            [self._make_task(1, "Test Task")]
        )
        result = self._get_func()()
        self.assertIn("description", result["results"]["data"][0]["fields"])

    def test_description_included_when_true(self):
        """Description is present when include_description=True."""
        self.mock_client.maniphest.search_tasks.return_value = self._make_search_result(
            [self._make_task(1, "Test Task")]
        )
        result = self._get_func()(include_description=True)
        self.assertIn("description", result["results"]["data"][0]["fields"])

    def test_description_stripped_when_false(self):
        """Description is absent when include_description=False."""
        self.mock_client.maniphest.search_tasks.return_value = self._make_search_result(
            [self._make_task(1, "Test Task", "Long description to be stripped")]
        )
        result = self._get_func()(include_description=False)
        self.assertNotIn("description", result["results"]["data"][0]["fields"])

    def test_other_fields_preserved_when_description_stripped(self):
        """Metadata fields survive when include_description=False."""
        self.mock_client.maniphest.search_tasks.return_value = self._make_search_result(
            [self._make_task(42, "Important Task")]
        )
        result = self._get_func()(include_description=False)
        fields = result["results"]["data"][0]["fields"]
        self.assertEqual(fields["name"], "Important Task")
        self.assertEqual(fields["status"]["value"], "open")
        self.assertEqual(fields["priority"]["value"], 50)

    def test_all_tasks_stripped_in_multi_task_result(self):
        """Every task has its description stripped, not just the first."""
        tasks = [self._make_task(i, f"Task {i}", f"Description {i}") for i in range(5)]
        self.mock_client.maniphest.search_tasks.return_value = self._make_search_result(
            tasks
        )
        result = self._get_func()(include_description=False)
        for task in result["results"]["data"]:
            self.assertNotIn("description", task["fields"])

    def test_no_error_when_task_has_no_description_field(self):
        """Tasks missing a description field are handled without error."""
        task = {
            "id": 1,
            "type": "TASK",
            "phid": "PHID-TASK-0000000001",
            "fields": {"name": "No-description task", "status": {"value": "open"}},
        }
        self.mock_client.maniphest.search_tasks.return_value = self._make_search_result(
            [task]
        )
        result = self._get_func()(include_description=False)
        self.assertTrue(result["success"])
        self.assertNotIn("description", result["results"]["data"][0]["fields"])

    def test_empty_result_list_handled_gracefully(self):
        """Empty data list with include_description=False does not raise."""
        self.mock_client.maniphest.search_tasks.return_value = self._make_search_result(
            []
        )
        result = self._get_func()(include_description=False)
        self.assertTrue(result["success"])
        self.assertEqual(result["results"]["data"], [])


def _capture_tools(get_client_func):
    """Register the MCP tools and return them by name, undecorated by FastMCP."""
    captured_tools = {}

    def fake_tool(*args, **kwargs):
        def decorator(func):
            captured_tools[func.__name__] = func
            return func

        return decorator

    mock_mcp = Mock()
    mock_mcp.tool = fake_tool
    register_tools(mock_mcp, get_client_func)
    return captured_tools


class TestTaskCustomFields(unittest.TestCase):
    """Integration tests for the custom_fields parameter of the task tools.

    The test Phorge image defines a select field "custom.repository" with the
    options "example/repo-one" and "example/repo-two" (tests/Dockerfile).
    """

    def setUp(self):
        config = PhabricatorConfig(require_token=False)
        self.client = PhabricatorClient(config.url, config.token)
        self.tools = _capture_tools(lambda: self.client)

    def _get_fields(self, task_id):
        result = self.client.maniphest.search_tasks(constraints={"ids": [task_id]})
        return result["data"][0]["fields"]

    def test_create_with_custom_field(self):
        """pha_task_create sets the custom field and returns the full task."""
        result = self.tools["pha_task_create"](
            title="Task with repository",
            description="Created with a custom field",
            custom_fields={"custom.repository": "example/repo-one"},
        )

        self.assertTrue(result["success"], result)
        task = result["task"]
        self.assertEqual(task["title"], "Task with repository")
        self.assertEqual(task["description"], "Created with a custom field")
        self.assertIn("uri", task)
        self.assertEqual(
            self._get_fields(int(task["id"]))["custom.repository"], "example/repo-one"
        )

    def test_create_without_custom_fields(self):
        """pha_task_create still works with only a title and an owner."""
        owner_phid = self.client.user.whoami()["phid"]
        result = self.tools["pha_task_create"](
            title="Plain task", owner_phid=owner_phid
        )

        self.assertTrue(result["success"], result)
        self.assertEqual(result["task"]["title"], "Plain task")
        self.assertEqual(result["task"]["ownerPHID"], owner_phid)
        self.assertIsNone(
            self._get_fields(int(result["task"]["id"])).get("custom.repository")
        )

    def test_update_custom_field(self):
        """pha_task_update changes the custom field."""
        created = self.tools["pha_task_create"](
            title="Task to update",
            custom_fields={"custom.repository": "example/repo-one"},
        )
        task_id = created["task"]["id"]

        result = self.tools["pha_task_update"](
            task_id=task_id,
            custom_fields={"custom.repository": "example/repo-two"},
        )

        self.assertTrue(result["success"], result)
        self.assertEqual(
            self._get_fields(int(task_id))["custom.repository"], "example/repo-two"
        )

    def test_invalid_custom_field_key(self):
        """A key without the "custom." prefix is rejected before any request."""
        result = self.tools["pha_task_create"](
            title="Task with invalid field",
            custom_fields={"repository": "example/repo-one"},
        )

        self.assertFalse(result["success"])
        self.assertEqual(result["error_code"], "VALIDATION_ERROR")
        self.assertIn("repository", result["error"])


class TestTextFormat(unittest.TestCase):
    """Tests for the format parameter of the tools that write Remarkup text."""

    WRAPPED = "one\ntwo\n\n- three\n  four"
    JOINED = "one two\n\n- three four"

    # Each tool with its required parameters and its text parameters.
    TOOLS = (
        ("pha_task_create", {"title": "Task"}, ["description"]),
        ("pha_task_update", {"task_id": "1"}, ["description"]),
        ("pha_task_add_comment", {"task_id": "1"}, ["comment"]),
        ("pha_repository_create", {"name": "Repository"}, ["description"]),
        (
            "pha_diff_create",
            {"diff_id": "PHID-DIFF-abc", "title": "Revision"},
            ["summary", "test_plan"],
        ),
        ("pha_diff_add_comment", {"revision_id": "D1"}, ["comment"]),
        (
            "pha_diff_update",
            {"revision_id": "D1"},
            ["summary", "test_plan", "comment"],
        ),
        ("pha_project_create", {"name": "Project"}, ["description"]),
        ("pha_project_update", {"project_phid": "PHID-PROJ-abc"}, ["description"]),
    )

    def _sent_values(self, name, required, text_parameters, **kwargs):
        """Call a tool and return the text values it passes to the client."""
        client = MagicMock()
        text = dict.fromkeys(text_parameters, self.WRAPPED)
        result = _capture_tools(lambda: client)[name](**required, **text, **kwargs)
        self.assertTrue(result["success"], result)

        values = []
        for call in client.mock_calls:
            values.extend(call.kwargs.values())
            values.extend(t["value"] for t in call.kwargs.get("transactions", []))
        return [value for value in values if value in (self.WRAPPED, self.JOINED)]

    def test_text_is_unchanged_by_default(self):
        """Without format, every tool sends the text as it is."""
        for name, required, text_parameters in self.TOOLS:
            with self.subTest(name):
                self.assertEqual(
                    self._sent_values(name, required, text_parameters),
                    [self.WRAPPED] * len(text_parameters),
                )

    def test_markdown_lines_are_joined(self):
        """With format="markdown", every tool joins the wrapped lines."""
        for name, required, text_parameters in self.TOOLS:
            with self.subTest(name):
                self.assertEqual(
                    self._sent_values(
                        name, required, text_parameters, format="markdown"
                    ),
                    [self.JOINED] * len(text_parameters),
                )

    def test_phorge_stores_joined_description(self):
        """Phorge stores the joined text."""
        config = PhabricatorConfig(require_token=False)
        client = PhabricatorClient(config.url, config.token)
        result = _capture_tools(lambda: client)["pha_task_create"](
            title="Task in Markdown", description=self.WRAPPED, format="markdown"
        )

        self.assertTrue(result["success"], result)
        self.assertEqual(result["task"]["description"], self.JOINED)


class TestTaskCreateReadBackFailure(unittest.TestCase):
    """Unit test for pha_task_create when reading the created task fails."""

    def test_read_back_failure_returns_created_task_identifiers(self):
        mock_client = Mock()
        mock_client.maniphest.edit_task.return_value = {
            "object": {"id": 42, "phid": "PHID-TASK-abc"},
            "transactions": [],
        }
        mock_client.maniphest.get_task.side_effect = ConnectionError("timeout")
        tools = _capture_tools(lambda: mock_client)

        result = tools["pha_task_create"](
            title="Task", custom_fields={"custom.repository": "example/repo-one"}
        )

        self.assertFalse(result["success"])
        self.assertEqual(result["task"], {"id": 42, "phid": "PHID-TASK-abc"})
        self.assertIn("T42", result["error"])
        transactions = mock_client.maniphest.edit_task.call_args.kwargs["transactions"]
        self.assertEqual(
            transactions,
            [
                {"type": "title", "value": "Task"},
                {"type": "custom.repository", "value": "example/repo-one"},
            ],
        )


class TestRepositoryFallbacks(unittest.TestCase):
    """Unit tests for the fallbacks of the repository tools on errors."""

    def test_repository_info_short_name_error_falls_back_to_name_match(self):
        """pha_repository_info finds the repository by name if shortNames fails."""
        repo = {"phid": "PHID-REPO-abc", "fields": {"name": "my-repo"}}
        mock_client = Mock()
        mock_client.diffusion.search_repositories.side_effect = [
            PhabricatorAPIError("Unknown constraint shortNames"),
            {"data": [repo]},
        ]
        tools = _capture_tools(lambda: mock_client)

        result = tools["pha_repository_info"](repository_identifier="my-repo")

        self.assertEqual(result, {"success": True, "repository": repo})

    def test_file_content_that_is_not_utf8_is_returned_unchanged(self):
        """pha_repository_file_content returns non-UTF-8 content as base64."""
        content = base64.b64encode(b"\xff\xfe\x00binary").decode("ascii")
        mock_client = Mock()
        mock_client.diffusion.file_content_query.return_value = {
            "filePHID": "PHID-FILE-abc"
        }
        mock_client.file.download_file.return_value = content
        tools = _capture_tools(lambda: mock_client)

        result = tools["pha_repository_file_content"](
            repository="my-repo", file_path="image.bin"
        )

        self.assertTrue(result["success"])
        self.assertEqual(result["file_content"], content)

    def test_diff_from_content_lookup_error_uses_phid_identifier(self):
        """pha_diff_create_from_content uses a PHID identifier if the lookup fails."""
        mock_client = Mock()
        mock_client.diffusion.search_repositories.side_effect = PhabricatorAPIError(
            "Network error"
        )
        mock_client.differential.create_raw_diff.return_value = {"id": 1}
        tools = _capture_tools(lambda: mock_client)

        result = tools["pha_diff_create_from_content"](
            diff_content="diff", repository="PHID-REPO-abc"
        )

        self.assertTrue(result["success"])
        mock_client.differential.create_raw_diff.assert_called_once_with(
            diff="diff", repository_phid="PHID-REPO-abc"
        )


if __name__ == "__main__":
    unittest.main()
