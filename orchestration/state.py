from typing import Annotated, TypedDict     # define the expected keys and value types of a dictionary
from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages

class AgentState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]
    user_query: str
    operations_result: str
    knowledge_result: str
    next_agent: str
    task: str
    final_answer: str
    steps: int