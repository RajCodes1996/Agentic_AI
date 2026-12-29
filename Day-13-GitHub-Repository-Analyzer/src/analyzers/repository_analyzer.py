
from pathlib import PurePosixPath


class RepositoryStructureAnalyzer:

    IMPORTANT_FILES = {
        "readme.md",
        "readme.rst",
        "requirements.txt",
        "pyproject.toml",
        "package.json",
        "dockerfile",
        "makefile",
        "cargo.toml",
        "go.mod",
        "pom.xml"
    }

    def analyze(self, repository_data):

        if not isinstance(repository_data, dict):
            raise ValueError("Repository data must be a dictionary.")

        tree = repository_data.get("tree")

        if not isinstance(tree, list):
            raise ValueError("Repository tree must be a list.")

        files = []
        directories = []

        for item in tree:

            if not isinstance(item, dict):
                continue

            path = item.get("path")
            item_type = item.get("type")

            if not isinstance(path, str) or not path.strip():
                continue

            if item_type == "blob":
                files.append(path)

            elif item_type == "tree":
                directories.append(path)

        extensions = {}

        for file_path in files:

            filename = PurePosixPath(file_path).name
            suffix = PurePosixPath(filename).suffix.lower()

            extension = suffix if suffix else "no_extension"

            extensions[extension] = (
                extensions.get(extension, 0) + 1
            )

        extensions = dict(
            sorted(extensions.items())
        )

        top_level_items = []

        for item in tree:

            if not isinstance(item, dict):
                continue

            path = item.get("path")
            item_type = item.get("type")

            if (
                isinstance(path, str)
                and path.strip()
                and "/" not in path
                and item_type in {"blob", "tree"}
            ):

                top_level_items.append({
                    "name": path,
                    "type": (
                        "file" if item_type == "blob"
                        else "directory"
                    )
                })

        important_files = sorted({
            PurePosixPath(path).name
            for path in files
            if PurePosixPath(path).name.lower()
            in self.IMPORTANT_FILES
        })

        return {
            "repository": repository_data.get("repository"),
            "total_files": len(files),
            "total_directories": len(directories),
            "file_extensions": extensions,
            "important_files": important_files,
            "top_level_items": sorted(
                top_level_items,
                key=lambda item: item["name"].lower()
            ),
            "truncated": bool(
                repository_data.get("truncated", False)
            )
        }