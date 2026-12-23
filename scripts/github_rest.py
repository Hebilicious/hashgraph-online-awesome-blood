"""Small, bounded GitHub REST helpers shared by trusted automation scripts."""

from __future__ import annotations

import base64
import json
import re
from dataclasses import dataclass
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlencode
from urllib.request import Request, urlopen

API_ROOT = "https://api.github.com"
REQUEST_TIMEOUT_SECONDS = 30
MAX_JSON_BYTES = 4 * 1024 * 1024
MAX_README_BYTES = 1024 * 1024
USER_AGENT = "awesome-blood-automation"
REPOSITORY_RE = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")
SHA_RE = re.compile(r"^[0-9a-fA-F]{40}$")
USER_LOGIN_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9-]{0,99}$")
BOT_LOGIN_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9-]{0,99}\[bot\]$")


class GitHubApiError(RuntimeError):
    """A bounded GitHub API failure."""

    def __init__(self, message: str, status: int | None = None):
        super().__init__(message)
        self.status = status


@dataclass(frozen=True)
class PullRequest:
    number: int
    title: str
    author_login: str
    head_sha: str
    base_sha: str
    head_repository: str
    author_is_bot: bool = False

    def is_automation_author(self) -> bool:
        return self.author_is_bot or bool(BOT_LOGIN_RE.fullmatch(self.author_login))


def valid_login(login: str) -> bool:
    return bool(USER_LOGIN_RE.fullmatch(login) or BOT_LOGIN_RE.fullmatch(login))


def require_repository(repository: str) -> str:
    if not REPOSITORY_RE.fullmatch(repository):
        raise ValueError("repository must be an owner/repository pair")
    return repository


def repository_path(repository: str, suffix: str = "") -> str:
    require_repository(repository)
    owner, name = repository.split("/", 1)
    if not suffix.startswith("/") and suffix:
        raise ValueError("repository API suffix must be absolute")
    return f"/repos/{quote(owner, safe='')}/{quote(name, safe='')}{suffix}"


def github_api(
    path: str,
    token: str,
    *,
    method: str = "GET",
    payload: object | None = None,
    max_bytes: int = MAX_JSON_BYTES,
) -> object:
    """Call the GitHub REST API with bounded input and output."""

    if not path.startswith("/") or path.startswith("//") or ".." in path:
        raise ValueError("GitHub API paths must be absolute and normalized")
    headers = {
        "Accept": "application/vnd.github+json",
        "Authorization": f"Bearer {token}",
        "User-Agent": USER_AGENT,
    }
    data = None
    if payload is not None:
        headers["Content-Type"] = "application/json"
        data = json.dumps(payload, separators=(",", ":")).encode("utf-8")
    request = Request(f"{API_ROOT}{path}", headers=headers, method=method, data=data)
    try:
        with urlopen(request, timeout=REQUEST_TIMEOUT_SECONDS) as response:
            body = response.read(max_bytes + 1)
    except HTTPError as error:
        detail = error.read(2000).decode("utf-8", errors="replace").strip()
        suffix = f": {detail[:300]}" if detail else ""
        raise GitHubApiError(f"GitHub API {method} {path} failed: HTTP {error.code}{suffix}", error.code) from error
    except (URLError, TimeoutError, OSError) as error:
        raise GitHubApiError(f"GitHub API {method} {path} failed: {error}") from error
    if len(body) > max_bytes:
        raise GitHubApiError(f"GitHub API {method} {path} exceeded {max_bytes} bytes")
    try:
        return json.loads(body.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise GitHubApiError(f"GitHub API {method} {path} returned invalid JSON") from error


def paginate_list(path: str, token: str, *, max_pages: int = 20) -> list[object]:
    """Fetch a bounded number of pages from a GitHub REST list endpoint."""

    values: list[object] = []
    for page in range(1, max_pages + 1):
        separator = "&" if "?" in path else "?"
        query = urlencode({"per_page": 100, "page": page})
        payload = github_api(f"{path}{separator}{query}", token)
        if not isinstance(payload, list):
            raise GitHubApiError(f"GitHub API returned a non-list response for {path}")
        values.extend(payload)
        if len(payload) < 100:
            return values
    raise GitHubApiError(f"GitHub API pagination for {path} exceeded {max_pages} pages")


def content_file(repository: str, path: str, ref: str, token: str, *, max_bytes: int = MAX_README_BYTES) -> str:
    """Read one UTF-8 file at an exact immutable commit SHA."""

    if not SHA_RE.fullmatch(ref):
        raise GitHubApiError(f"ref for {path} must be an exact 40-character commit SHA")
    if not path or path.startswith("/") or ".." in path.split("/"):
        raise GitHubApiError(f"unsafe repository content path: {path!r}")
    encoded_path = "/".join(quote(part, safe="") for part in path.split("/"))
    query = urlencode({"ref": ref})
    payload = github_api(repository_path(repository, f"/contents/{encoded_path}?{query}"), token)
    if not isinstance(payload, dict) or payload.get("type") != "file":
        raise GitHubApiError(f"{repository}/{path} is not a file")
    encoded = payload.get("content")
    if not isinstance(encoded, str):
        raise GitHubApiError(f"GitHub did not return content for {repository}/{path}")
    try:
        raw = base64.b64decode(encoded, validate=False)
    except ValueError as error:
        raise GitHubApiError(f"could not decode {repository}/{path}") from error
    if len(raw) > max_bytes:
        raise GitHubApiError(f"{repository}/{path} exceeds {max_bytes} bytes")
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError as error:
        raise GitHubApiError(f"{repository}/{path} is not UTF-8") from error


def parse_pull_request(payload: object) -> PullRequest | None:
    """Validate one REST pull-request payload, returning None when closed."""

    if not isinstance(payload, dict) or payload.get("state", "open") != "open":
        return None
    number = payload.get("number")
    title = payload.get("title")
    user = payload.get("user")
    head = payload.get("head")
    base = payload.get("base")
    author = user.get("login") if isinstance(user, dict) else None
    author_type = user.get("type") if isinstance(user, dict) else None
    head_sha = head.get("sha") if isinstance(head, dict) else None
    base_sha = base.get("sha") if isinstance(base, dict) else None
    head_repo = head.get("repo") if isinstance(head, dict) else None
    head_repository = head_repo.get("full_name") if isinstance(head_repo, dict) else None
    if not isinstance(number, int) or isinstance(number, bool) or number < 1:
        raise GitHubApiError("pull request payload has an invalid number")
    if not isinstance(title, str):
        raise GitHubApiError(f"pull request #{number} has an invalid title")
    if not isinstance(author, str) or not valid_login(author):
        raise GitHubApiError(f"pull request #{number} has an invalid author login")
    if not isinstance(head_sha, str) or not SHA_RE.fullmatch(head_sha):
        raise GitHubApiError(f"pull request #{number} has an invalid head SHA")
    if not isinstance(base_sha, str) or not SHA_RE.fullmatch(base_sha):
        raise GitHubApiError(f"pull request #{number} has an invalid base SHA")
    if not isinstance(head_repository, str) or not REPOSITORY_RE.fullmatch(head_repository):
        raise GitHubApiError(f"pull request #{number} has no accessible head repository")
    return PullRequest(
        number=number,
        title=title,
        author_login=author,
        head_sha=head_sha.lower(),
        base_sha=base_sha.lower(),
        head_repository=head_repository,
        author_is_bot=author_type == "Bot",
    )


def list_open_pull_requests(repository: str, token: str, pr_number: int | None = None) -> list[PullRequest]:
    """List open pull requests as data only; no pull-request code is checked out."""

    require_repository(repository)
    if pr_number is not None:
        payload = github_api(repository_path(repository, f"/pulls/{pr_number}"), token)
        pull = parse_pull_request(payload)
        return [pull] if pull is not None else []

    pulls: list[PullRequest] = []
    for item in paginate_list(repository_path(repository, "/pulls?state=open"), token, max_pages=20):
        pull = parse_pull_request(item)
        if pull is not None:
            pulls.append(pull)
    return pulls
