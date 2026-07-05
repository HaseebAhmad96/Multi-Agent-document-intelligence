from langgraph.graph import StateGraph, END

from state import AgentState
from agents.supervisor_agent import SupervisorAgent, RouteAfterSupervisor, RouteAfterOutputSafety
from agents.retriever_agent import RetrieverAgent
from agents.analyst_agent import AnalystAgent
from agents.writer_agent import WriterAgent
from agents.safety_agent import CheckInputSafety, CheckOutputSafety
from rich.console import Console

console = Console()

MAX_RETRIES = 2

def HumanApprovalNode(state: AgentState) -> AgentState:
    
    console.print(f"\n[bold red]\t HUMAN APPROVAL REQUIRED[/bold red]")
    console.print(f"Reason: {state.get('approvalReason', '')}")
    console.print(f"Query: {state.get('userQuery', '')}")

    answer = input("\nApprove this action? (yes/no): ").strip().lower()

    if answer != "yes":
        console.print("[yellow]Action rejected by user.[/yellow]")
        return {
            **state,
            "awaitingApproval": False,
            "finalAnswer": "Action was rejected by the user and not processed.",
            "inputSafe": True,
            "outputSafe": True,
            "safetyNotes": "User manually rejected the action.",
            "citedSources": [],
        }

    console.print("[green]Approved. Proceeding...[/green]")
    return {**state, "awaitingApproval": False}

def RouteAfterApproval(state: AgentState) -> str:
    
    if state.get("finalAnswer"):
        return "end"
    
    return "parallel_node"

def ParallelInputSafetyAndRetrieval(state: AgentState) -> AgentState:
   
    safetyState = CheckInputSafety(state)
    retrieverState = RetrieverAgent(state)

    return {
        **state,
        "inputSafe": safetyState.get("inputSafe", True),
        "safetyNotes": safetyState.get("safetyNotes", "All clear."),
        "retrievedChunks": retrieverState.get("retrievedChunks", []),
    }

def RouteAfterParallel(state: AgentState) -> str:
    
    if not state.get("inputSafe", True):
        console.print("[red]Input flagged - blocking pipeline.[/red]")
        return "blocked"
    
    return "analyst"

def BlockedNode(state: AgentState) -> AgentState:
    
    return {
        **state,
        "finalAnswer": "Your query was flagged as potentially unsafe and was not processed.",
        "outputSafe": True,
        "citedSources": [],
    }

def OutputSafetyNode(state: AgentState) -> AgentState:
    return CheckOutputSafety(state)

def RouteAfterOutputSafetyWithRetry(state: AgentState) -> str:
 
    if state.get("outputSafe", True):
        return "end"

    notes = state.get("safetyNotes", "")
    retryCount = notes.count("RETRY")

    if retryCount < MAX_RETRIES:
        
        console.print(f"[yellow]Output unsafe - retrying Writer (attempt {retryCount + 1}/{MAX_RETRIES})...[/yellow]")
        return "writer"

    console.print("[red]Max retries reached - returning best available answer.[/red]")
    return "end"

def BuildGraph(checkpointer) -> StateGraph:
    
    graph = StateGraph(AgentState)

    graph.add_node("supervisor", SupervisorAgent)
    graph.add_node("human_approval", HumanApprovalNode)
    graph.add_node("parallel_node", ParallelInputSafetyAndRetrieval)
    graph.add_node("analyst", AnalystAgent)
    graph.add_node("writer", WriterAgent)
    graph.add_node("output_safety", OutputSafetyNode)
    graph.add_node("blocked", BlockedNode)

    graph.set_entry_point("supervisor")

    graph.add_conditional_edges(
        "supervisor",
        RouteAfterSupervisor,
        {
            "human_approval": "human_approval",
            "parallel_node": "parallel_node",
        },
    )

    graph.add_conditional_edges(
        "human_approval",
        RouteAfterApproval,
        {
            "end": END,
            "parallel_node": "parallel_node",
        },
    )

    graph.add_conditional_edges(
        "parallel_node",
        RouteAfterParallel,
        {
            "analyst": "analyst",
            "blocked": "blocked",
        },
    )

    graph.add_edge("analyst", "writer")
    graph.add_edge("writer", "output_safety")

    graph.add_conditional_edges(
        "output_safety",
        RouteAfterOutputSafetyWithRetry,
        {
            "writer": "writer",
            "end": END,
        },
    )

    graph.add_edge("blocked", END)

    return graph.compile(checkpointer = checkpointer)