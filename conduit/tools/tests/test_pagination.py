"""Tests for pagination utilities."""

from conduit.tools.pagination import _add_pagination_metadata


class TestPaginationMetadata:
    """Test pagination metadata functions."""

    def test_add_pagination_metadata_with_cursor(self):
        """Test adding pagination metadata with cursor."""
        result = {"data": [1, 2, 3]}
        cursor = {"after": "token123", "limit": 50}

        enhanced_result = _add_pagination_metadata(result, cursor)

        assert "pagination" in enhanced_result
        assert enhanced_result["pagination"]["cursor"] == cursor
        assert enhanced_result["pagination"]["has_more"] is True
        assert enhanced_result["pagination"]["limit"] == 50

    def test_add_pagination_metadata_without_cursor(self):
        """Test adding pagination metadata without cursor."""
        result = {"data": [1, 2, 3]}

        enhanced_result = _add_pagination_metadata(result)

        assert "pagination" not in enhanced_result

    def test_add_pagination_metadata_with_empty_cursor(self):
        """Test adding pagination metadata with empty cursor."""
        result = {"data": [1, 2, 3]}
        cursor = {"after": None, "limit": 100}

        enhanced_result = _add_pagination_metadata(result, cursor)

        assert "pagination" in enhanced_result
        assert enhanced_result["pagination"]["has_more"] is False
