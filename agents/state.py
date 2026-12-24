from typing import Annotated
from typing_extensions import TypedDict

from langchain_core.messages import AnyMessage
from langgraph.graph import add_messages


class AgentState(TypedDict):

    messages: Annotated[list[AnyMessage], add_messages]

    # Trusted customer identity supplied by the application
    customer_id: int