from langchain_core.prompts import PromptTemplate
from utils.prompts import TECHNICAL_PROMPT
from utils.helpers import get_llm
from utils.logger import get_logger
from rag.retriever import retrieve_context
logger = get_logger(__name__)
_APPROVAL_TRIGGERS = ["compensation", "escalat"]
def technical_agent(state: dict) -> dict:
    state["execution_path"].append("technical_agent")
    state["department"] = "Technical Support"
    query = state.get("query", "")
    logger.info("Technical Agent processing query.")
    context = retrieve_context(query)
    state["retrieved_context"] = context
    llm = get_llm()
    prompt = PromptTemplate.from_template(TECHNICAL_PROMPT)
    chain = prompt | llm
    response = chain.invoke({"query": query, "context": context})
    state["agent_response"] = response.content
    query_lower = query.lower()
    state["requires_approval"] = any(t in query_lower for t in _APPROVAL_TRIGGERS)
    return state