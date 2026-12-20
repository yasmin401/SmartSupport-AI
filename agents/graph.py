from langgraph.graph import StateGraph, START, END
from langgraph.prebuilt import ToolNode, tools_condition

from agents.state import AgentState
from agents.nodes import chatbot_node
from tools.product_tools import available_tools


# Create Graph Builder
builder = StateGraph(AgentState)


# Register Nodes
builder.add_node("chatbot", chatbot_node)

builder.add_node(
    "tools",
    ToolNode(available_tools)
)


# Starting Point
builder.add_edge(START, "chatbot")


# Conditional Routing
builder.add_conditional_edges(
    "chatbot",
    tools_condition,
    {
        "tools": "tools",
        "__end__": END
    }
)


# After Tool Execution, Return to Chatbot
builder.add_edge("tools", "chatbot")


# Compile Graph
graph = builder.compile()