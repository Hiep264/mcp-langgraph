from typing import TypedDict, Annotated
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.prebuilt import ToolNode, tools_condition
from langchain_core.messages import HumanMessage, ToolMessage
import os
from dotenv import load_dotenv
import asyncio
from mcp_test import MCPClient, load_mcp_tools
from operator import add

load_dotenv()


class GraphState(TypedDict):
    messages: Annotated[list, add_messages]


async def setup_agent():
    """Initialize the agent with MCP tools"""
    
    # Initialize MCP client
    mcp_client = MCPClient(server_url="http://127.0.0.1:8080/sse")
    
    # Get tools from MCP server
    print("Connecting to MCP server and loading tools...")
    await mcp_client.connect()

    # Fetch MCP tools
    print("Fetching tools from MCP server...")
    mcp_tools = await load_mcp_tools(mcp_client)
    print(f"Loaded {len(mcp_tools)} tools from MCP server.")
    for tool in mcp_tools:
        print(f" - {tool.name}: {tool.description}")
    
    # Initialize LLM with tools
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
    llm = ChatGoogleGenerativeAI(
        model="gemini-2.5-flash",
        api_key=GEMINI_API_KEY,
        temperature=0
    )
    llm_with_tools = llm.bind_tools(mcp_tools)
    
    # Build graph
    graph_builder = StateGraph(GraphState)
    
    def chatbot_node(state: GraphState) -> GraphState:
        """Main chatbot node that decides whether to use tools"""
        response = llm_with_tools.invoke(state["messages"])
        return {"messages": [response]}
    
    # Add nodes
    graph_builder.add_node("chatbot", chatbot_node)
    graph_builder.add_node("tools", ToolNode(mcp_tools))
    
    # Add edges
    graph_builder.add_edge(START, "chatbot")
    graph_builder.add_conditional_edges(
        "chatbot",
        tools_condition,
        {
            "tools": "tools",
            END: END
        }
    )
    graph_builder.add_edge("tools", "chatbot")
    
    graph = graph_builder.compile()
    
    return graph, mcp_tools


async def run_chatbot():
    """Main chatbot loop"""
    graph, tools = await setup_agent()
    
    print("\n" + "="*60)
    print("Chatbot started with MCP tools!")
    print("Available commands:")
    print("  - 'exit' or 'quit' to stop")
    print("  - 'tools' to list available tools")
    print("="*60 + "\n")
    
    state: GraphState = {"messages": []}
    
    while True:
        user_input = input("You: ").strip()
        
        if not user_input:
            continue
            
        if user_input.lower() in ["exit", "quit"]:
            print("Goodbye!")
            break
            
        if user_input.lower() == "tools":
            print("\nAvailable MCP Tools:")
            for tool in tools:
                print(f"  - {tool.name}: {tool.description}")
            print()
            continue
        
        # Add user message to state
        state = await graph.ainvoke({
            "messages": state["messages"] + [HumanMessage(content=user_input)]
        })
        
        # Get the last AI message
        ai_message = state["messages"][-1]
        print(f"Bot: {ai_message.content}\n")


if __name__ == "__main__":
    asyncio.run(run_chatbot())