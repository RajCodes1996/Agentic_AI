import re
import base64
import binascii
from urllib.parse import quote
import requests
import os
from dotenv import load_dotenv

load_dotenv()

class RepositoryFetcher:

    GITHUB_API_URL = "https://api.github.com"
    TIMEOUT = 20

    def __init__(self):

        self.session = requests.Session()

        token = os.getenv("GITHUB_TOKEN")

        headers = {
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "GitHub-Repository-Analyzer",
        }

        if token:
            headers["Authorization"] = f"Bearer {token}"

        self.session.headers.update(headers)

    def parse_repository_url(self, repository_url):

        if (
            not isinstance(repository_url, str)
            or not repository_url.strip()
        ):
            raise ValueError("Repository URL cannot be empty.")

        repository_url = repository_url.strip()

        pattern = (
            r"^https?://github\.com/"
            r"([A-Za-z0-9-]+)/"
            r"([A-Za-z0-9_.-]+)/?$"
        )

        match = re.fullmatch(
            pattern,
            repository_url.rstrip("/")
        )

        if not match:
            raise ValueError(
                "Invalid GitHub repository URL. "
                "Expected: https://github.com/owner/repository"
            )

        owner, repository = match.groups()

        repository = repository.removesuffix(".git")

        if not repository:
            raise ValueError("Repository name cannot be empty.")

        return owner, repository

    def _get(self, endpoint):

        url = f"{self.GITHUB_API_URL}{endpoint}"

        try:

            response = self.session.get(
                url,
                timeout=self.TIMEOUT
            )

            if response.status_code == 404:
                raise ValueError(
                    "Repository not found or not publicly accessible."
                )

            if response.status_code == 403:
                raise RuntimeError(
                    "GitHub API access is restricted or rate-limited."
                )

            response.raise_for_status()

            return response.json()

        except requests.RequestException as error:

            raise RuntimeError(
                f"GitHub API request failed: {error}"
            ) from error

    def get_repository_info(self, repository_url):

        owner, repository = self.parse_repository_url(
            repository_url
        )

        data = self._get(
            f"/repos/{owner}/{repository}"
        )

        return {
            "name": data.get("name"),
            "full_name": data.get("full_name"),
            "description": data.get("description"),
            "html_url": data.get("html_url"),
            "language": data.get("language"),
            "stars": data.get("stargazers_count", 0),
            "forks": data.get("forks_count", 0),
            "open_issues": data.get("open_issues_count", 0),
            "default_branch": data.get("default_branch"),
            "created_at": data.get("created_at"),
            "updated_at": data.get("updated_at"),
        }

    def get_repository_tree(self, repository_url):

        owner, repository = self.parse_repository_url(
            repository_url
        )

        repository_info = self.get_repository_info(
            repository_url
        )

        branch = repository_info["default_branch"]

        if not branch:
            raise RuntimeError(
                "Could not determine the repository's default branch."
            )

        data = self._get(
            f"/repos/{owner}/{repository}/git/trees/{branch}?recursive=1"
        )

        return {
            "repository": repository_info["full_name"],
            "tree": data.get("tree", []),
            "truncated": data.get("truncated", False)
        }

    MAX_FILE_SIZE = 100_000
    MAX_FILES = 10

    def get_file_content(
        self,
        repository_url,
        file_path,
        max_size=None
    ):
        if not isinstance(file_path, str) or not file_path.strip():
            raise ValueError("File path cannot be empty.")

        file_path = file_path.strip()

        path_parts = file_path.split("/")

        if (
            file_path.startswith("/")
            or "\\" in file_path
            or any(part in {"", ".", ".."} for part in path_parts)
        ):
            raise ValueError("Invalid repository file path.")

        if max_size is None:
            max_size = self.MAX_FILE_SIZE

        if not isinstance(max_size, int) or max_size <= 0:
            raise ValueError("max_size must be a positive integer.")

        owner, repository = self.parse_repository_url(repository_url)

        encoded_path = quote(file_path, safe="/")

        data = self._get(
            f"/repos/{owner}/{repository}/contents/{encoded_path}"
        )

        if not isinstance(data, dict):
            raise ValueError("Invalid GitHub file response.")

        if data.get("type") != "file":
            return None

        size = data.get("size")

        if not isinstance(size, int) or size < 0:
            raise ValueError("Invalid file size returned by GitHub.")

        if size > max_size:
            return None

        if data.get("encoding") != "base64":
            return None

        encoded_content = data.get("content")

        if not isinstance(encoded_content, str):
            return None

        try:
            decoded_bytes = base64.b64decode(
                encoded_content,
                validate=False
            )

            content = decoded_bytes.decode("utf-8")

        except (binascii.Error, UnicodeDecodeError):
            return None

        return content

    def get_file_contents(
        self,
        repository_url,
        file_paths,
        max_files=None,
        max_file_size=None
    ):
        if not isinstance(file_paths, (list, tuple)):
            raise ValueError("File paths must be a list or tuple.")

        if max_files is None:
            max_files = self.MAX_FILES

        if not isinstance(max_files, int) or max_files <= 0:
            raise ValueError("max_files must be a positive integer.")

        if max_file_size is None:
            max_file_size = self.MAX_FILE_SIZE

        if (
            not isinstance(max_file_size, int)
            or max_file_size <= 0
        ):
            raise ValueError(
                "max_file_size must be a positive integer."
            )

        file_contents = {}

        for file_path in file_paths:

            if len(file_contents) >= max_files:
                break

            if file_path in file_contents:
                continue

            content = self.get_file_content(
                repository_url=repository_url,
                file_path=file_path,
                max_size=max_file_size
            )

            if content is not None:
                file_contents[file_path] = content

        return file_contents