import httpx

from conduit.client.differential import DifferentialClient
from conduit.client.diffusion import DiffusionClient
from conduit.client.file import FileClient
from conduit.client.maniphest import ManiphestClient
from conduit.client.project import ProjectClient
from conduit.client.user import UserClient


class PhabricatorClient:
    """Client that gives access to the API clients over one HTTP connection pool."""

    def __init__(
        self,
        api_url: str,
        api_token: str,
        proxy: str | None = None,
        disable_cert_verify: bool = False,
    ):
        self.http_client = httpx.Client(
            headers={
                "Content-Type": "application/x-www-form-urlencoded",
                "User-Agent": "ModelContextProtocol/1.0 (Autonomous; +https://github.com/modelcontextprotocol/servers)",
            },
            timeout=30,
            follow_redirects=True,
            proxy=proxy,
            verify=not disable_cert_verify,
        )

        self.maniphest = ManiphestClient(api_url, api_token, self.http_client)
        self.differential = DifferentialClient(api_url, api_token, self.http_client)
        self.diffusion = DiffusionClient(api_url, api_token, self.http_client)
        self.project = ProjectClient(api_url, api_token, self.http_client)
        self.user = UserClient(api_url, api_token, self.http_client)
        self.file = FileClient(api_url, api_token, self.http_client)
