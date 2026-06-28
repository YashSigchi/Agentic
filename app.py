import sys
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from utils.config import Config
from utils.logger import get_logger
from graph.workflow import create_workflow
from rag.vectorstore import get_vectorstore
from memory.sqlite_memory import SQLiteMemory
console = Console()
logger = get_logger("app")
def _print_result(index: int, query: str, state: dict) -> None:
    intent = state.get("intent", "Unknown")
    confidence = state.get("confidence", 0.0)
    department = state.get("department", "—")
    context = state.get("retrieved_context", "")
    approval_required = state.get("requires_approval", False)
    approval_status = state.get("approval_status", "N/A")
    path = " ➔ ".join(state.get("execution_path", []))
    response = state.get("final_response", "No response generated.")
    context_preview = (context[:200] + "…") if len(context) > 200 else context
    if not context_preview:
        context_preview = "(none — memory query)"
    console.print()
    console.print("[bold cyan]" + "=" * 60 + "[/bold cyan]")
    console.print(f"[bold cyan]  QUERY {index}[/bold cyan]")
    console.print("[bold cyan]" + "=" * 60 + "[/bold cyan]")
    info = Table.grid(padding=(0, 2))
    info.add_column(style="bold yellow", min_width=22)
    info.add_column()
    info.add_row("Customer Query", query)
    info.add_row("Intent", f"{intent}")
    info.add_row("Confidence", f"{confidence:.2f}")
    info.add_row("Department", department)
    info.add_row("Retrieved Context", context_preview)
    info.add_row("Approval Required", "Yes ⚠️" if approval_required else "No")
    if approval_required:
        info.add_row("Approval Status", approval_status)
    info.add_row("Execution Path", path)
    console.print(info)
    console.print()
    console.print(
        Panel(
            response,
            title="[bold green]Final Response (Supervisor Reviewed)[/bold green]",
            border_style="green",
            padding=(1, 2),
        )
    )
    console.print("[bold cyan]" + "=" * 60 + "[/bold cyan]")
def init_system():
    console.print()
    console.print(
        Panel.fit(
            "[bold blue]AI Powered Customer Support Automation System[/bold blue]\n"
            f"[dim]Provider: {Config.LLM_PROVIDER.upper()}  •  Model: {Config.MODEL_NAME}[/dim]",
            border_style="blue",
        )
    )
    with console.status("[bold green]Initialising system (vectorstore + database)…[/bold green]"):
        get_vectorstore()
        db = SQLiteMemory()
        app = create_workflow()
    console.print("[bold green]✔ System ready.[/bold green]\n")
    return app, db
def run_demo(app, db) -> None:
    queries = [
        "What are the pricing plans available for your software?",
        "I forgot my account password.",
        "My application crashes whenever I upload a file.",
        "I need a refund for my annual subscription.",
        "What was my previous support issue?",
    ]
    customer_name = "David"
    for idx, query in enumerate(queries, start=1):
        console.print(f"\n[bold magenta]>>> Running Query {idx} of {len(queries)}[/bold magenta]")
        console.print(f"[white]Customer ({customer_name}):[/white] {query}\n")
        state = {
            "query": query,
            "customer_name": customer_name,
            "execution_path": [],
        }
        try:
            final_state = app.invoke(state)
        except Exception as exc:
            logger.error("Workflow failed for query %d: %s", idx, exc)
            console.print(f"[bold red]Error:[/bold red] {exc}")
            continue
        _print_result(idx, query, final_state)
        db.insert_interaction(
            customer_name=customer_name,
            query=query,
            intent=final_state.get("intent", "Unknown"),
            department=final_state.get("department", ""),
            response=final_state.get("final_response", ""),
        )
    console.print("\n[bold blue]═══ Demo completed successfully! ═══[/bold blue]\n")
def interactive_chat(app, db) -> None:
    console.print("\n[bold cyan]" + "=" * 25 + "[/bold cyan]")
    console.print("[bold cyan]ABC Technologies Support[/bold cyan]")
    console.print("[bold cyan]" + "=" * 25 + "[/bold cyan]\n")
    console.print("Type your question below.\n\nType \"exit\" to quit.\n")
    customer_name = "InteractiveUser"
    query_count = 0
    while True:
        try:
            query = console.input("[bold]You:[/bold]\n").strip()
            if query.lower() in ["exit", "quit", "bye"]:
                console.print("\nGoodbye!\n")
                break
            if not query:
                continue
            query_count += 1
            state = {
                "query": query,
                "customer_name": customer_name,
                "execution_path": [],
            }
            console.print("\n[bold]Assistant:[/bold]")
            final_state = app.invoke(state)
            _print_result(query_count, query, final_state)
            db.insert_interaction(
                customer_name=customer_name,
                query=query,
                intent=final_state.get("intent", "Unknown"),
                department=final_state.get("department", ""),
                response=final_state.get("final_response", ""),
            )
        except KeyboardInterrupt:
            console.print("\nGoodbye!\n")
            break
        except Exception as exc:
            logger.error("Workflow failed for interactive query: %s", exc)
            console.print(f"\n[bold red]Error:[/bold red] {exc}\n")
def main() -> None:
    console.print(Panel.fit("[bold magenta]Choose Mode[/bold magenta]\n\n1. Assignment Demo\n2. Interactive Chat\n3. Demo + Chat", border_style="magenta"))
    choice = console.input("\n[bold]Selection:[/bold] ").strip()
    if choice not in ["1", "2", "3"]:
        console.print("[bold red]Invalid selection. Exiting.[/bold red]")
        sys.exit(1)
    app, db = init_system()
    if choice in ["1", "3"]:
        run_demo(app, db)
    if choice in ["2", "3"]:
        interactive_chat(app, db)
if __name__ == "__main__":
    try:
        Config.validate()
    except ValueError as exc:
        console.print(f"[bold red]Configuration Error:[/bold red] {exc}")
        console.print(
            "[dim]Copy .env.example to .env and set your API key.[/dim]"
        )
        sys.exit(1)
    main()