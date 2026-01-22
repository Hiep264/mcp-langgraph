import asyncio
from typing import Any, Dict, Optional

from mcp import ClientSession
from mcp.client.sse import sse_client
from mcp.types import CallToolResult

from langchain_core.tools import StructuredTool
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.prebuilt import create_react_agent
from langchain_core.messages import HumanMessage, AIMessage

from dotenv import load_dotenv
import os

# =========================
# ENV + LLM
# =========================
load_dotenv()
API_KEY = os.getenv("GEMINI_API_KEY")

llm = ChatGoogleGenerativeAI(
    model="gemini-2.0-flash",
    temperature=0,
    api_key=API_KEY,
)

# =========================
# MCP TOOL WRAPPER
# =========================
def make_langchain_tool(
    session: ClientSession,
    tool_name: str,
    tool,
):
    async def tool_func(**kwargs) -> str:
        try:
            result: CallToolResult = await session.call_tool(tool_name, kwargs)
            if result.content:
                return result.content[0].text
            return ""
        except Exception as e:
            return f"Error calling {tool_name}: {str(e)}"

    return StructuredTool.from_function(
        coroutine=tool_func,
        name=tool_name,
        description=tool.description or "No description available",
    )

# =========================
# MAIN
# =========================
async def main():
    print("Starting MCP client...")

    async with sse_client("http://127.0.0.1:8080/sse") as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            # ---- Discover tools
            tools_result = await session.list_tools()
            tools = tools_result.tools

            print(f"Discovered {len(tools)} tools from MCP server.")

            langchain_tools = []
            for tool in tools:
                print(f"   - {tool.name}: {tool.description}")
                langchain_tools.append(
                    make_langchain_tool(session, tool.name, tool)
                )

            # ---- Agent (use LangGraph's create_react_agent)
            agent = create_react_agent(
                model=llm,
                tools=langchain_tools,
            )

            chat_history: list = []

            # ---- REPL loop
            while True:
                user_input = input("\nUser: ")
                if user_input.lower() in {"exit", "quit"}:
                    print("Exiting...")
                    break

                # Use ainvoke for async execution
                response = await agent.ainvoke({
                    "messages": chat_history + [HumanMessage(content=user_input)]
                })

                # Extract the last message content
                output = response["messages"][-1].content

                chat_history.append(HumanMessage(content=user_input))
                chat_history.append(AIMessage(content=output))

                print(f"AI: {output}")


if __name__ == "__main__":
    asyncio.run(main())