
from typing import TypedDict, Any


class RepositoryState(TypedDict, total=False):
    repository_url: str
    repository_info: dict[str, Any]
    repository_data: dict[str, Any]
    structure_analysis: dict[str, Any]
    dependency_analysis: dict[str, Any]
    file_contents: dict[str, str]
    code_analysis: dict[str, Any]
    final_report: dict[str, Any]
