from typing import Any, Optional
from typing_extensions import TypedDict

class AgentState(TypedDict):
    query: str
    intent: str
    response: str
    final_message: str