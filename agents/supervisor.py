from langchain_core.prompts import PromptTemplate
from utils.prompts import SUPERVISOR_PROMPT
from utils.helpers import get_llm
from utils.logger import get_logger
logger = get_logger(__name__)
_REJECTION_RESPONSE = (
    "We sincerely apologize, but after careful review your request could not "
    "be approved at this time. This decision has been made in accordance with "
    "our company policies. If you believe this is an error or would like to "
    "discuss further, please contact us and we will be happy to assist you."
)
def supervisor(state: dict) -> dict:
    state["execution_path"].append("supervisor")
    logger.info("Supervisor reviewing draft response.")
    query = state.get("query", "")
    draft = state.get("agent_response", "")
    approval_status = state.get("approval_status")
    if state.get("requires_approval") and approval_status == "Rejected":
        logger.info("Supervisor: request was rejected — generating polite decline.")
        state["supervisor_response"] = _REJECTION_RESPONSE
        state["final_response"] = _REJECTION_RESPONSE
        return state
    llm = get_llm()
    prompt = PromptTemplate.from_template(SUPERVISOR_PROMPT)
    chain = prompt | llm
    response = chain.invoke({"query": query, "draft_response": draft})
    state["supervisor_response"] = response.content
    state["final_response"] = response.content
    return state