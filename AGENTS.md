# Conduit MCP Server - AI Development Guide

## Repository Status

This repository (pfrenssen/conduit) is maintained as an independent fork of cortex-app/conduit, which is no longer developed. Develop on `main`. GitHub records the repository as a fork, so `gh` defaults to upstream: open pull requests with `gh pr create --repo pfrenssen/conduit`. Do not open pull requests to cortex-app/conduit: upstream does not review outside contributions, and the open ones (#40, #43, #44, #45, #47) stay as they are.

## Architecture Overview

Conduit is a Model Context Protocol (MCP) server that provides seamless integration with Phabricator and Phorge APIs through a modular client pattern with unified entry points.

### Core Architecture
- **Main Server** (`conduit/conduit.py`): FastMCP-based server with dual transport modes (stdio/HTTP-SSE)
- **Unified Client** (`conduit/client/unified.py`): Gives access to the modular clients over one HTTP connection pool
- **Modular Clients** (`conduit/client/*.py`): Specialized clients for different Phabricator APIs

### Supported APIs
- **Maniphest**: Task management (search, create, edit tasks, get transaction history)
- **Differential**: Code review (search, create, manage revisions)
- **Diffusion**: Repository management (search, browse, commits, file content with base64 decoding)
- **File**: File download
- **User**: User management (information, queries)
- **Project**: Project management (search, create, edit, workboards)

## Development Workflow

### Environment Setup

The project needs Python 3.15 or later (`requires-python` in `pyproject.toml`). Create the virtual environment `.venv/` with the project and the dependency versions of `uv.lock`, and install the git pre-commit hook:
```bash
uv sync && uv run prek install
```

CI and the `Dockerfile` install the versions of `uv.lock` too. `uv run` first brings `.venv/` in line with `uv.lock`, so run every command through it. Dependabot proposes updates of `uv.lock` every week (`.github/dependabot.yml`). After a change of the dependencies in `pyproject.toml`, run `uv lock` and commit `uv.lock`.

The server reads its configuration from environment variables: `PHABRICATOR_TOKEN`, `PHABRICATOR_URL`, and optionally `PHABRICATOR_PROXY` (e.g. `socks5://127.0.0.1:1080`) and `PHABRICATOR_DISABLE_CERT_VERIFY=1` (security risk).

### MCP Server Execution Modes

The Conduit MCP Server supports two execution modes:

#### 1. Stdio Mode (Default)
- **Required**: `PHABRICATOR_TOKEN`, `PHABRICATOR_URL`
- **Run**: `uv run python run.py`

#### 2. HTTP Mode (Streamable HTTP or SSE)
- **Required**: `PHABRICATOR_URL` only
- **Token**: Provided via HTTP header `X-PHABRICATOR-TOKEN`
- **Run**: `uv run python run.py --transport http --host 127.0.0.1 --port 8000` (endpoint `/mcp`), or `--transport sse` (endpoint `/sse`)
- Without `--transport`, `--host` or `--port` selects SSE for backward compatibility

### Testing
To run unittests, you need to install Docker on your environment to run Phorge in the background.
```bash
cd tests
docker build -t phorge_debug .
docker run -d --rm -p 8080:80 --name phorge_debug phorge_debug
```
Use `docker ps` to determine whether the user has run the phorge image already. The phorge_debug container will automatically initialize the Phorge environment, enable username/password authorization, and generate a User API key for the default admin user with password `Passw0rd`. By default, you can access your locally running Phorge instance at http://127.0.0.1:8080/.

`docker exec phorge_debug /usr/local/bin/get-api-token.sh` prints the User API token. Run the tests with the token read from the container, so it never appears in the command:
```bash
PHABRICATOR_TOKEN="$(docker exec phorge_debug /usr/local/bin/get-api-token.sh)" \
PHABRICATOR_URL=http://127.0.0.1:8080/api/ uv run pytest
```

**Note on Testing Strategy**: The unit tests in this project are designed to test against live Phabricator/Phorge instances without mocking. This ensures all code works correctly with real API responses. Tests accept a `PHABRICATOR_URL` and `PHABRICATOR_TOKEN` environment variable to connect to the test instance. All tests in `conduit/client/tests/` and `conduit/tests/` are integration tests that verify real API behavior.

### Code Quality Tools
- **Security**: bandit scanning (`.bandit_scan.cfg`)
- **Pre-commit**: `prek` runs the checks of `.pre-commit-config.yaml` on every commit; `uv run prek run -a` runs them on all files, as CI does. Ruff is not pinned: the hooks run its latest release through `uvx`

## API Patterns

### Client Usage Patterns
```python
client = PhabricatorClient(api_url, api_token)

# Access specialized modules
tasks = client.maniphest.search_tasks(constraints={"statuses": ["open"]})
revisions = client.differential.search_revisions(
    constraints={"authorPHIDs": [user_phid]}
)
```

Add a client method only together with the tool that uses it.

### MCP Tool Development
- All tools use `@handle_api_errors` decorator for structured error responses
- Use type-safe transaction objects from `conduit.client.types` for updates
- Follow naming convention: `pha_<module>_<action>` (e.g., `pha_task_search_advanced`)
- A tool that writes Remarkup text takes `format: TextFormat = "remarkup"` and passes the text through `_to_remarkup()`, so that callers can send wrapped Markdown with `format="markdown"`

### Differential Tools Usage Patterns
```python
# Get revision with complete diff history
result = pha_diff_get("D123")
revision = result["revision"]
current_diff_phid = revision["fields"]["diffPHID"]
all_diffs = revision["all_diffs"]  # All historical diffs

# Get specific diff content using PHID
diff_content = pha_diff_get_content(current_diff_phid)
raw_diff = diff_content["diff_content"]

# Get repository file content with automatic base64 decoding
file_result = pha_repository_file_content(
    repository="repo_name", file_path="path/to/file.txt"
)
file_content = file_result["file_content"]  # Already decoded text
```

### Maniphest Tools Usage Patterns
```python
# Get task transaction history including comments
transactions_result = pha_task_get_transactions(task_id="1234")
transactions_data = transactions_result["transactions"]
transactions = transactions_data["data"]

# Each transaction contains:
# - type: Transaction type (comment, status, priority, etc.)
# - authorPHID: Author PHID
# - dateCreated: Creation timestamp
# - comments: Comment content (for comment-type transactions)
# - oldValue/newValue: Before/after values (for field changes)
```

### Error Handling
```python
# Structured error responses
{
    "success": False,
    "error": "Authentication failed: Invalid API token",
    "error_code": "AUTH_ERROR",
    "suggestion": "Verify your PHABRICATOR_TOKEN environment variable",
}
```

## Key Conventions

### Transaction Pattern
```python
# Use transaction objects for updates
transactions = [
    ManiphestTaskTransactionTitle(type="title", value=new_title),
    ManiphestTaskTransactionStatus(type="status", value="open"),
]
client.maniphest.edit_task(task_id, transactions)
```

### Configuration Management
- Environment-based configuration via `PhabricatorConfig` class
- Token validation (must be exactly 32 characters)
- URL normalization (adds trailing slash if missing)

## Critical Integration Points

### Docker Test Environment
- Uses Phorge (Phabricator fork) in Docker for integration tests
- Bootstrap script creates admin user and generates API token
- Test database setup with MySQL

### FastMCP Integration
- Tool registration in `register_tools()` function
- One cached client in stdio mode; a new client with the token of the request in HTTP mode
- Error boundary handling with structured responses

### HTTP Client Configuration
- httpx with connection pooling
- Proxy support
- Certificate verification control for corporate environments

## File Structure Guidelines

- **Client Modules**: One per Phabricator API (maniphest.py, differential.py, etc.)
- **Type Definitions**: Centralized in `conduit/client/types.py`
- **Utilities**: Shared functionality in `conduit/utils/` (errors, responses, parameters, markdown)
- **Tools**: MCP tool definitions in `conduit/main_tools.py`
- **Tests**: Mirror source structure in `conduit/client/tests/`
- **Tool Helpers**: Error handling and pagination metadata for the tools in `conduit/tools/` (handlers.py, pagination.py)

## Common Pitfalls

1. **Token Format**: API tokens must be exactly 32 characters
2. **URL Format**: Must start with `http://` or `https://`
3. **Pagination**: Always handle cursor-based pagination for large result sets
4. **Error Codes**: Use structured error responses, not raw exceptions
5. **Diff Content Access**: Use `pha_diff_get_content()` with PHID format, not numeric IDs
6. **Revision History**: `pha_diff_get()` returns all diffs via `all_diffs` field for complete history
7. **File Content Encoding**: `pha_repository_file_content()` returns decoded content, not base64
8. **Task Transaction History**: Transaction IDs should be in PHID format for `transaction.search` API
9. **Task Comments**: Use `pha_task_get_transactions()` to retrieve both comments and field changes

## FastMCP Debugging Guide

### Inspect the Tools an Agent Sees
Registering the tools needs no Phorge instance. Run with `uv run python`:
```python
import asyncio
from fastmcp import FastMCP
from conduit.main_tools import register_tools


async def main():
    mcp = FastMCP("test")
    register_tools(mcp, lambda: None)
    tools = await mcp.list_tools()  # a list of Tool objects
    print(len(tools), [t.name for t in tools])
    tool = next(t for t in tools if t.name == "pha_task_create")
    print(tool.description)  # the docstring text before "Args:"
    print(tool.parameters)  # JSON schema with per-parameter descriptions


asyncio.run(main())
```

### FastMCP Key Points
- FastMCP turns each `Args:` entry of a tool docstring into the `description` of that parameter in the input schema; the tool description is the docstring text before `Args:`, and the `Returns:` section is dropped
- Tools must be defined inside `register_tools()` function
- Use `@mcp.tool()` decorator to expose functions
- Error handling with `@handle_api_errors` decorator