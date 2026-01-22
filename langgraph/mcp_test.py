import asyncio
from typing import Any, Dict, List, Optional

from mcp.client.sse import sse_client
from mcp.client.session import ClientSession

from langchain_core.tools import BaseTool
from pydantic import Field

class MCPClient:
    """
    MCP Client sử dụng SSE transport và ClientSession (ĐÚNG SPEC)
    """

    def __init__(self, server_url: str = "http://127.0.0.1:8080/sse"):
        self.server_url = server_url
        self._session: Optional[ClientSession] = None
        self._read = None
        self._write = None

    async def connect(self):
        """
        Open SSE transport + initialize MCP session
        """
        self._sse_cm = sse_client(self.server_url)
        self._read, self._write = await self._sse_cm.__aenter__()

        self._session = ClientSession(self._read, self._write)
        await self._session.__aenter__()

        # BẮT BUỘC theo MCP spec
        await self._session.initialize()

    async def close(self):
        if self._session:
            await self._session.__aexit__(None, None, None)
        if self._sse_cm:
            await self._sse_cm.__aexit__(None, None, None)

    async def list_tools(self):
        """
        MCP tools/list
        """
        result = await self._session.list_tools()
        return result.tools

    async def call_tool(self, name: str, arguments: Dict[str, Any]) -> str:
        """
        MCP tools/call
        """
        result = await self._session.call_tool(name, arguments)

        # FastMCP trả về content dạng list[TextContent]
        if result.content and len(result.content) > 0:
            return result.content[0].text

        return ""

class MCPTool(BaseTool):
    name: str
    description: str
    mcp_client: MCPClient = Field(exclude=True)

    async def _arun(self, **kwargs) -> str:
        return await self.mcp_client.call_tool(self.name, kwargs)

    def _run(self, **kwargs):
        raise RuntimeError(
            "MCPTool chỉ hỗ trợ async. Dùng ainvoke / ToolNode."
        )

async def load_mcp_tools(mcp_client: MCPClient) -> List[MCPTool]:
    tools = await mcp_client.list_tools()

    langchain_tools = []
    for tool in tools:
        langchain_tools.append(
            MCPTool(
                name=tool.name,
                description=tool.description or "",
                mcp_client=mcp_client,
            )
        )

    return langchain_tools
