from langchain_core.prompts import PromptTemplate
from memory.sqlite_memory import SQLiteMemory
from utils.prompts import MEMORY_PROMPT
from utils.helpers import get_llm
from utils.logger import get_logger
logger = get_logger(__name__)
def process_memory_query(state: dict) -> dict:
    query = state.get("query", "")
    customer_name = state.get("customer_name", "Anonymous")
    logger.info("Processing memory query for customer: %s", customer_name)
    state["execution_path"].append("memory_node")
    db = SQLiteMemory()
    history = db.get_history(customer_name)
    state["memory_context"] = history
    llm = get_llm()
    prompt = PromptTemplate.from_template(MEMORY_PROMPT)
    chain = prompt | llm
    response = chain.invoke({"query": query, "history": history})
    state["agent_response"] = response.content
    state["department"] = "Memory"
    state["requires_approval"] = False
    return state