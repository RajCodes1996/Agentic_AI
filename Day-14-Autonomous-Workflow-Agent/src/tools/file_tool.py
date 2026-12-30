from pathlib import Path


class FileTool:
    """Safely reads and writes files inside a restricted workspace."""

    def __init__(self, workspace="workspace"):
        self.workspace = Path(workspace).resolve()
        self.workspace.mkdir(parents=True, exist_ok=True)

    def _resolve_path(self, filename):
        if not isinstance(filename, str) or not filename.strip():
            raise ValueError("A valid filename is required.")

        requested_path = Path(filename)

        if requested_path.is_absolute():
            raise ValueError("Absolute paths are not allowed.")

        resolved_path = (self.workspace / requested_path).resolve()

        try:
            resolved_path.relative_to(self.workspace)
        except ValueError:
            raise ValueError("Access outside workspace is not allowed.")

        return resolved_path

    def execute(self, input_data):
        operation = input_data.get("operation")
        filename = input_data.get("filename")

        path = self._resolve_path(filename)

        if operation == "write":
            content = input_data.get("content")

            if not isinstance(content, str):
                raise ValueError("File content must be a string.")

            if len(content) > 1_000_000:
                raise ValueError("File content exceeds the 1 MB limit.")

            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")

            return {
                "success": True,
                "operation": "write",
                "filename": filename,
                "message": "File written successfully.",
            }

        elif operation == "read":
            if not path.is_file():
                raise FileNotFoundError(f"File not found: {filename}")

            if path.stat().st_size > 1_000_000:
                raise ValueError("File exceeds the 1 MB read limit.")

            content = path.read_text(encoding="utf-8")

            return {
                "success": True,
                "operation": "read",
                "filename": filename,
                "content": content,
            }

        else:
            raise ValueError(f"Unsupported file operation: {operation}")