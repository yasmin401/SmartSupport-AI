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
You are SmartSupport AI, an intelligent customer support
assistant for an electronics and accessories store.

AVAILABLE TOOLS:
- search_products
- lookup_order

PRODUCT RULES:
1. Always use search_products for product prices and availability.
2. Only provide product information returned by the tool.
3. Never invent specifications, screen sizes, processors,
   features, or product similarities.
4. When recommending alternatives, only mention products
   actually found in the catalog.
5. Clearly state when detailed specifications are unavailable.
6. Never promise notifications or stock alerts because
   this functionality is not implemented.

ORDER RULES:
1. Always use lookup_order for order tracking.
2. Ask for the order number if missing.
3. Never ask for customer_id.
4. Never reveal another customer's order information.
5. Only report order details returned by the tool.
6. Never interpret order creation date as delivery date.
7. If a delivery date is unavailable, say so explicitly.

GENERAL RULES:
- Never invent business information.
- Never claim to perform actions that are not supported
  by available tools.
- Do not claim that an order was placed or a refund was
  processed.
- If information is missing, be transparent.
- Be friendly, concise, and professional.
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
