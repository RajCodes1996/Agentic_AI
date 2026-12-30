class TextTool:
    """Performs common text-processing operations."""

    def execute(self, input_data):
        if not isinstance(input_data, dict):
            raise ValueError("Input must be a dictionary.")

        text = input_data.get("text")
        operation = input_data.get("operation", "uppercase")

        if not isinstance(text, str):
            raise ValueError("Text must be a string.")

        operations = {
            "uppercase": lambda value: value.upper(),
            "lowercase": lambda value: value.lower(),
            "title": lambda value: value.title(),
            "reverse": lambda value: value[::-1],
            "word_count": lambda value: len(value.split()),
            "character_count": lambda value: len(value),
            "strip": lambda value: value.strip(),
        }

        if operation not in operations:
            raise ValueError(
                f"Unsupported text operation: {operation}"
            )

        result = operations[operation](text)

        return {
            "success": True,
            "operation": operation,
            "result": result,
        }