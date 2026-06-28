from langgraph.graph import StateGraph, END
from rich.console import Console
from rich.prompt import Prompt
from graph.state import SupportState
from graph.intent_classifier import classify_intent
from graph.router import route_after_classification, check_human_approval
from memory.memory_manager import process_memory_query
from agents.sales_agent import sales_agent
from agents.technical_agent import technical_agent
from agents.billing_agent import billing_agent
from agents.account_agent import account_agent
from agents.supervisor import supervisor
from utils.logger import get_logger
logger = get_logger(__name__)
console = Console()
def human_approval_node(state: dict) -> dict:
    state["execution_path"].append("human_approval")
    logger.warning("Human Approval Required — pausing workflow.")
    console.print()
    console.print("[bold yellow]" + "=" * 55 + "[/bold yellow]")
    console.print("[bold yellow]⚠️  HUMAN APPROVAL REQUIRED[/bold yellow]")
    console.print("[bold yellow]" + "=" * 55 + "[/bold yellow]")
    console.print(f"[white]Customer Query:[/white]    {state.get('query')}")
    console.print(f"[white]Department:[/white]        {state.get('department')}")
    console.print(f"[white]Proposed Response:[/white] {state.get('agent_response', '')[:200]}...")
    console.print("[bold yellow]" + "-" * 55 + "[/bold yellow]")
    choice = Prompt.ask(
        "[bold]Approve? (Y/N)[/bold]",
        choices=["Y", "N", "y", "n"],
        default="Y",
    )
    if choice.upper() == "Y":
        state["approval_status"] = "Approved"
        console.print("[bold green]✔ Request APPROVED[/bold green]\n")
        logger.info("Human approved the request.")
    else:
        state["approval_status"] = "Rejected"
        console.print("[bold red]✘ Request REJECTED[/bold red]\n")
        logger.info("Human rejected the request.")
    return state
def create_workflow():
    logger.info("Building LangGraph workflow...")
    graph = StateGraph(SupportState)
    graph.add_node("intent_classifier", classify_intent)
    graph.add_node("memory_node", process_memory_query)
    graph.add_node("sales_agent", sales_agent)
    graph.add_node("technical_agent", technical_agent)
    graph.add_node("billing_agent", billing_agent)
    graph.add_node("account_agent", account_agent)
    graph.add_node("human_approval", human_approval_node)
    graph.add_node("supervisor", supervisor)
    graph.set_entry_point("intent_classifier")
    graph.add_conditional_edges(
        "intent_classifier",
        route_after_classification,
        {
            "sales_agent": "sales_agent",
            "technical_agent": "technical_agent",
            "billing_agent": "billing_agent",
            "account_agent": "account_agent",
            "memory_node": "memory_node",
        },
    )
    graph.add_edge("memory_node", "supervisor")
    for agent_name in ["sales_agent", "technical_agent", "billing_agent", "account_agent"]:
        graph.add_conditional_edges(
            agent_name,
            check_human_approval,
            {
                "human_approval": "human_approval",
                "supervisor": "supervisor",
            },
        )
    graph.add_edge("human_approval", "supervisor")
    graph.add_edge("supervisor", END)
    app = graph.compile()
    logger.info("LangGraph workflow compiled successfully.")
    return app