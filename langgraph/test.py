from typing import TypedDict, Annotated
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.prebuilt import tool_node, ToolNode, tools_condition
from langchain_community.utilities import GoogleSearchAPIWrapper
import os
from dotenv import load_dotenv
load_dotenv()


class GraphState(TypedDict):
    messages: Annotated[list, add_messages]
    
graph_builder = StateGraph(GraphState)
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
LANGSMITH_API_KEY = os.getenv("LANGSMITH_API_KEY")
llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", api_key=GEMINI_API_KEY, temperature=0)

def chatbot_node(old_state: GraphState) -> GraphState:
    response = llm.invoke(old_state["messages"])
    return {"messages": [response]}
graph_builder.add_node("chatbot", chatbot_node)

graph_builder.add_edge(START, "chatbot")
graph_builder.add_edge("chatbot", END)
graph = graph_builder.compile()


from langchain_core.messages import HumanMessage

print("Chatbot started. Gõ 'exit' để thoát.\n")

state: GraphState = {"messages": []}

while True:
    user_input = input("You: ")
    if user_input.lower() in ["exit", "quit"]:
        break
    print(f"state before: {state}")
    # thêm message của user vào state
    state = graph.invoke({
        "messages": state["messages"] + [HumanMessage(content=user_input)]
    })
    print(f"state after: {state}")
    # message cuối cùng là của AI
    ai_message = state["messages"][-1]
    print(f"Bot: {ai_message.content}\n")
