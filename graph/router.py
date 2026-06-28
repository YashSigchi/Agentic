from utils.logger import get_logger
logger = get_logger(__name__)
def route_after_classification(state: dict) -> str:
    intent = state.get("intent", "")
    logger.info("Router: intent is '%s'", intent)
    routing_map = {
        "Sales": "sales_agent",
        "Technical Support": "technical_agent",
        "Billing": "billing_agent",
        "Account": "account_agent",
        "Memory": "memory_node",
    }
    target = routing_map.get(intent)
    if target:
        return target
    logger.warning("Unknown intent '%s' — defaulting to technical_agent.", intent)
    return "technical_agent"
def check_human_approval(state: dict) -> str:
    if state.get("requires_approval", False):
        logger.info("Router: directing to human approval node.")
        return "human_approval"
    logger.info("Router: no approval needed — directing to supervisor.")
    return "supervisor"