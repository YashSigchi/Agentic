from typing import Optional
from typing_extensions import TypedDict
class SupportState(TypedDict):
    customer_name: str
    query: str
    intent: Optional[str]
    confidence: Optional[float]
    department: Optional[str]
    retrieved_context: Optional[str]
    memory_context: Optional[str]
    agent_response: Optional[str]
    supervisor_response: Optional[str]
    final_response: Optional[str]
    requires_approval: bool
    approval_status: Optional[str]  
    execution_path: list[str]