
from langgraph.graph import StateGraph, START, END

from src.graph.state import RepositoryState
from src.services.repository_fetcher import RepositoryFetcher
from src.analyzers.repository_analyzer import RepositoryStructureAnalyzer
from src.analyzers.dependency_analyzer import DependencyAnalyzer
from src.agents.code_analysis_agent import CodeAnalysisAgent


class RepositoryAnalysisWorkflow:

    SOURCE_EXTENSIONS = {
        ".py", ".js", ".jsx", ".ts", ".tsx",
        ".java", ".cpp", ".c", ".cs", ".go",
        ".rs", ".rb", ".php", ".swift", ".kt"
    }

    MANIFEST_FILES = {
        "requirements.txt",
        "package.json",
        "pyproject.toml",
        "cargo.toml",
        "go.mod",
        "pom.xml"
    }

    MAX_FILES = 10

    def __init__(
        self,
        repository_fetcher=None,
        structure_analyzer=None,
        dependency_analyzer=None,
        code_analysis_agent=None
    ):
        self.repository_fetcher = (
            repository_fetcher or RepositoryFetcher()
        )

        self.structure_analyzer = (
            structure_analyzer or RepositoryStructureAnalyzer()
        )

        self.dependency_analyzer = (
            dependency_analyzer or DependencyAnalyzer()
        )

        self.code_analysis_agent = (
            code_analysis_agent or CodeAnalysisAgent()
        )

        builder = StateGraph(RepositoryState)

        builder.add_node("fetch_repository", self.fetch_repository)
        builder.add_node("analyze_structure", self.analyze_structure)
        builder.add_node("fetch_files", self.fetch_files)
        builder.add_node("analyze_dependencies", self.analyze_dependencies)
        builder.add_node("analyze_code", self.analyze_code)
        builder.add_node("build_report", self.build_report)

        builder.add_edge(START, "fetch_repository")
        builder.add_edge("fetch_repository", "analyze_structure")
        builder.add_edge("analyze_structure", "fetch_files")
        builder.add_edge("fetch_files", "analyze_dependencies")
        builder.add_edge("analyze_dependencies", "analyze_code")
        builder.add_edge("analyze_code", "build_report")
        builder.add_edge("build_report", END)

        self.graph = builder.compile()

    def fetch_repository(self, state):
        repository_url = state.get("repository_url")

        if not isinstance(repository_url, str) or not repository_url.strip():
            raise ValueError("Repository URL cannot be empty.")

        repository_info = (
            self.repository_fetcher.get_repository_info(repository_url)
        )

        repository_data = (
            self.repository_fetcher.get_repository_tree(repository_url)
        )

        return {
            "repository_info": repository_info,
            "repository_data": repository_data
        }

    def analyze_structure(self, state):
        result = self.structure_analyzer.analyze(
            state["repository_data"]
        )

        return {"structure_analysis": result}

    def _select_files(self, tree):
        selected = []
        seen = set()

        for item in tree:
            if not isinstance(item, dict):
                continue

            if item.get("type") != "blob":
                continue

            path = item.get("path")

            if not isinstance(path, str) or not path.strip():
                continue

            filename = path.rsplit("/", 1)[-1].lower()

            extension = (
                "." + filename.rsplit(".", 1)[-1]
                if "." in filename else ""
            )

            is_manifest = filename in self.MANIFEST_FILES
            is_source = extension in self.SOURCE_EXTENSIONS

            if (is_manifest or is_source) and path not in seen:
                selected.append(path)
                seen.add(path)

            if len(selected) >= self.MAX_FILES:
                break

        return selected

    def fetch_files(self, state):
        tree = state["repository_data"].get("tree", [])

        selected_files = self._select_files(tree)

        file_contents = self.repository_fetcher.get_file_contents(
            repository_url=state["repository_url"],
            file_paths=selected_files,
            max_files=self.MAX_FILES
        )

        return {"file_contents": file_contents}

    def analyze_dependencies(self, state):
        result = self.dependency_analyzer.analyze(
            repository_data=state["repository_data"],
            file_contents=state.get("file_contents", {})
        )

        return {"dependency_analysis": result}

    def analyze_code(self, state):
        file_contents = state.get("file_contents", {})

        source_files = {
            path: content
            for path, content in file_contents.items()
            if (
                "." in path.rsplit("/", 1)[-1]
                and (
                    "." + path.rsplit(".", 1)[-1].lower()
                ) in self.SOURCE_EXTENSIONS
            )
        }

        if not source_files:
            return {
                "code_analysis": {
                    "analysis": (
                        "No supported source files were available "
                        "for AI code analysis."
                    ),
                    "files_analyzed": [],
                    "total_files_analyzed": 0,
                    "characters_analyzed": 0
                }
            }

        result = self.code_analysis_agent.analyze(source_files)

        return {"code_analysis": result}

    def build_report(self, state):
        report = {
            "repository": state["repository_info"],
            "structure": state["structure_analysis"],
            "dependencies": state["dependency_analysis"],
            "code_analysis": state["code_analysis"]
        }

        return {"final_report": report}

    def run(self, repository_url):
        if not isinstance(repository_url, str) or not repository_url.strip():
            raise ValueError("Repository URL cannot be empty.")

        return self.graph.invoke({
            "repository_url": repository_url.strip()
        })
