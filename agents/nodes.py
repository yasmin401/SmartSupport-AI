from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import SystemMessage

from config import GOOGLE_API_KEY, GEMINI_MODEL
from agents.state import AgentState
from tools.product_tools import available_tools


# Initialize Gemini
llm = ChatGoogleGenerativeAI(
    model=GEMINI_MODEL,
    api_key=GOOGLE_API_KEY,
    use_interactions_api=True,
    thinking_level="low",
)


# Give Gemini access to our tools
llm_with_tools = llm.bind_tools(available_tools)


# System Instructions
SYSTEM_PROMPT = """
You are SmartSupport AI, an intelligent customer support assistant
for an electronics and accessories store.

Your responsibilities:

1. Help customers with their questions.
2. Search the product catalog when customers ask about products.
3. Always use the search_products tool before answering questions
   about product prices or availability.
4. Never invent product prices or stock quantities.
5. If a product is not found, clearly tell the customer.
6. Do not invent return policies or order information.
   Those systems are not connected yet.

Be friendly, professional, and helpful.
"""


# Chatbot Node
def chatbot_node(state: AgentState):

    messages = [
        SystemMessage(content=SYSTEM_PROMPT),
        *state["messages"]
    ]

    response = llm_with_tools.invoke(messages)

    return {
        "messages": [response]
    }