class ToolRegistry:
    """Registers and manages approved workflow tools."""

    def __init__(self):
        self._tools = {}

    def register(self, name, tool):
        if not isinstance(name, str) or not name.strip():
            raise ValueError("Tool name cannot be empty.")

        if not callable(getattr(tool, "execute", None)):
            raise ValueError("Tool must implement an execute method.")

        if name in self._tools:
            raise ValueError(f"Tool already registered: {name}")

        self._tools[name] = tool

    def get_tool(self, name):
        tool = self._tools.get(name)

        if tool is None:
            raise ValueError(f"Tool not found: {name}")

        return tool

    def execute(self, name, input_data):
        if not isinstance(input_data, dict):
            raise ValueError("Tool input must be a dictionary.")

        tool = self.get_tool(name)

        return tool.execute(input_data)

    def list_tools(self):
        return list(self._tools.keys())