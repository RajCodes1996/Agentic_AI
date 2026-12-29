
import json
import re
from pathlib import PurePosixPath


class DependencyAnalyzer:

    LANGUAGE_MAP = {
        ".py": "Python",
        ".js": "JavaScript",
        ".jsx": "JavaScript",
        ".ts": "TypeScript",
        ".tsx": "TypeScript",
        ".java": "Java",
        ".cpp": "C++",
        ".c": "C",
        ".cs": "C#",
        ".go": "Go",
        ".rs": "Rust",
        ".rb": "Ruby",
        ".php": "PHP",
        ".swift": "Swift",
        ".kt": "Kotlin",
        ".html": "HTML",
        ".css": "CSS",
        ".sql": "SQL"
    }

    def analyze(self, repository_data, file_contents=None):

        if not isinstance(repository_data, dict):
            raise ValueError("Repository data must be a dictionary.")

        tree = repository_data.get("tree")

        if not isinstance(tree, list):
            raise ValueError("Repository tree must be a list.")

        if file_contents is None:
            file_contents = {}

        if not isinstance(file_contents, dict):
            raise ValueError("File contents must be a dictionary.")

        language_counts = {}

        for item in tree:

            if not isinstance(item, dict):
                continue

            if item.get("type") != "blob":
                continue

            path = item.get("path")

            if not isinstance(path, str):
                continue

            extension = PurePosixPath(path).suffix.lower()

            language = self.LANGUAGE_MAP.get(extension)

            if language:
                language_counts[language] = (
                    language_counts.get(language, 0) + 1
                )

        language_counts = dict(
            sorted(
                language_counts.items(),
                key=lambda item: (-item[1])
            )
        )

        dependencies = set()
        dependency_files = []

        for file_path, content in file_contents.items():

            if not isinstance(file_path, str):
                continue

            if not isinstance(content, str):
                continue

            filename = PurePosixPath(file_path).name.lower()

            if filename == "requirements.txt":

                dependency_files.append(file_path)

                dependencies.update(
                    self._parse_requirements(content)
                )

            elif filename == "package.json":

                dependency_files.append(file_path)

                dependencies.update(
                    self._parse_package_json(content)
                )

        primary_language = (
            next(iter(language_counts))
            if language_counts
            else None
        )

        return {
            "languages": language_counts,
            "primary_language": primary_language,
            "total_languages": len(language_counts),
            "dependencies": sorted(dependencies),
            "total_dependencies": len(dependencies),
            "dependency_files": sorted(dependency_files)
        }

    def _parse_requirements(self, content):

        dependencies = set()

        for line in content.splitlines():

            line = line.strip()

            if not line or line.startswith("#"):
                continue

            if line.startswith(("-", "--")):
                continue

            match = re.match(
                r"^([A-Za-z0-9_.-]+)",
                line
            )

            if match:
                dependencies.add(
                    match.group(1).lower().replace("_", "-")
                )

        return dependencies

    def _parse_package_json(self, content):

        try:
            data = json.loads(content)

        except json.JSONDecodeError as error:
            raise ValueError(
                f"Invalid package.json content: {error}"
            ) from error

        if not isinstance(data, dict):
            raise ValueError(
                "package.json must contain a JSON object."
            )

        dependencies = set()

        for section in (
            "dependencies",
            "devDependencies"
        ):

            packages = data.get(section, {})

            if not isinstance(packages, dict):
                continue

            for package_name in packages:

                if isinstance(package_name, str):
                    dependencies.add(package_name)

        return dependencies
