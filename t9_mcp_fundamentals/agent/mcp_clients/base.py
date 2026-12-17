from abc import abstractmethod, ABC
from typing import Optional, Any

from mcp import Client
from mcp.types import CallToolResult, TextContent, GetPromptResult, ReadResourceResult, Resource, TextResourceContents, BlobResourceContents, Prompt
from pydantic import AnyUrl


class MCPClient(ABC):

    def __init__(self) -> None:
        self.client: Optional[Client] = None

    @abstractmethod
    async def __aenter__(self):
        ...

    @abstractmethod
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        ...

    async def get_tools(self) -> list[dict[str, Any]]:
        """Get available tools from MCP server"""
        if not self.client:
            raise RuntimeError("MCP client not connected. Call connect() first.")
        tools = await self.client.list_tools()          # which client method lists tools?
        return [
            {
                "type": "function",
                "function": {
                    "name": tool.name,
                    "description": tool.description,
                    "parameters": tool.input_schema     # the JSON Schema of the inputs
                },
            }
            for tool in tools.tools                # the list lives in an attribute
        ]

    async def call_tool(self, tool_name: str, tool_args: dict[str, Any]) -> Any:
        """Call a specific tool on the MCP server"""
        if not self.client:
            raise RuntimeError("MCP client not connected. Call connect() first.")

        tool_result: CallToolResult = await self.client.call_tool(tool_name, tool_args)

        if not tool_result.content:
            raise RuntimeError(f"No content returned from tool '{tool_name}'.")
        content = tool_result.content[0]
        print(f"    ⚙️: {content}\n")
        if isinstance(content, TextContent):
            return content.text
        return str(content)

    async def get_resources(self) -> list[Resource]:
        """Get available resources from MCP server"""
        if not self.client:
            raise RuntimeError("MCP client not connected.")
        try:
            result = await self.client.list_resources()        # lists resources
            return result.resources
        except Exception as e:
            print(f"Failed to get resources: {e}")
            return []            

    async def get_resource(self, uri: AnyUrl) -> str:
        """Get specific resource content"""
        if not self.client:
            raise RuntimeError("MCP client not connected.")

        resource_result: ReadResourceResult = await self.client.read_resource(str(uri))
        content = resource_result.contents[0]
        if isinstance(content, TextResourceContents):
            return content.text
        if isinstance(content, BlobResourceContents):
            return content.blob
        return str(content)
    
    async def get_prompts(self) -> list[Prompt]:
        """Get available prompts from MCP server"""
        if not self.client:
            raise RuntimeError("MCP client not connected.")
        try:
            result = await self.client.list_prompts()        # lists prompts
            return result.prompts
        except Exception as e:
            print(f"Failed to get prompts: {e}")
            return []

    async def get_prompt(self, name: str) -> str:
        """Get specific prompt content"""
        if not self.client:
            raise RuntimeError("MCP client not connected.")
        prompt_result : GetPromptResult = await self.client.get_prompt(name)
        combined_content = ""
        for message in prompt_result.messages:
            if hasattr(message, 'content'):
                if isinstance(message.content, TextContent):
                    combined_content += message.content.text + "\n"
                elif isinstance(message.content, str):
                    combined_content += message.content + "\n"
        return combined_content