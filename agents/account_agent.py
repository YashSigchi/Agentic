from langchain_core.prompts import PromptTemplate
from utils.prompts import ACCOUNT_PROMPT
from utils.helpers import get_llm
from utils.logger import get_logger
from rag.retriever import retrieve_context
logger = get_logger(__name__)
_APPROVAL_TRIGGERS = [
    "clos",            
    "deactivat",       
    "delete",
    "compensation",
    "escalat",
    "cancel",
]
def account_agent(state: dict) -> dict:
    state["execution_path"].append("account_agent")
    state["department"] = "Account"
    query = state.get("query", "")
    logger.info("Account Agent processing query.")
    context = retrieve_context(query)
    state["retrieved_context"] = context
    llm = get_llm()
    prompt = PromptTemplate.from_template(ACCOUNT_PROMPT)
    chain = prompt | llm
    response = chain.invoke({"query": query, "context": context})
    state["agent_response"] = response.content
    query_lower = query.lower()
    state["requires_approval"] = any(t in query_lower for t in _APPROVAL_TRIGGERS)
    if state["requires_approval"]:
        logger.info("Account Agent: human approval required for this request.")
    return state