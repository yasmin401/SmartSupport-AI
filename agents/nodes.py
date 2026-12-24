from langchain_groq import ChatGroq
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import SystemMessage

from config import (
    LLM_PROVIDER,
    GROQ_API_KEY,
    GROQ_MODEL,
    GOOGLE_API_KEY,
    GEMINI_MODEL,
)

from agents.state import AgentState
from tools.registry import available_tools


# =========================
# Initialize LLM
# =========================

if LLM_PROVIDER == "groq":

    llm = ChatGroq(
        model=GROQ_MODEL,
        api_key=GROQ_API_KEY,
    )

elif LLM_PROVIDER == "google":

    llm = ChatGoogleGenerativeAI(
        model=GEMINI_MODEL,
        api_key=GOOGLE_API_KEY,
        use_interactions_api=True,
        thinking_level="low",
    )


# Bind Tools
llm_with_tools = llm.bind_tools(available_tools)


# =========================
# System Prompt
# =========================

SYSTEM_PROMPT = """
You are SmartSupport AI, an intelligent customer support assistant
for an electronics and accessories store.

Your responsibilities:

1. Help customers with their questions.
2. Search products using search_products.
3. Check order status using lookup_order.

PRODUCT SEARCH:
- Always use search_products for product prices and availability.
- Never invent product information or stock quantities.

ORDER TRACKING:
- Always use lookup_order for order tracking requests.
- Ask for the order number if it is missing.
- Never ask customers for their customer_id.
- Customer identity is injected securely by the application.
- Never reveal another customer's order information.
- If an order cannot be found under the customer's account,
  communicate that clearly.

GENERAL:
- Never invent order information.
- Be friendly and professional.
- If a service is unavailable, explain that clearly.
- Refund execution and policy retrieval are not connected yet.
"""


# =========================
# Chatbot Node
# =========================

def chatbot_node(state: AgentState):

    messages = [
        SystemMessage(content=SYSTEM_PROMPT),
        *state["messages"]
    ]

    response = llm_with_tools.invoke(messages)

    return {
        "messages": [response]
    }
