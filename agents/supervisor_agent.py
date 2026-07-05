from langchain_groq import ChatGroq
from state import AgentState
from rich.console import Console
import config

console = Console()

llm = ChatGroq(
    api_key = config.groqApiKey,
    model = config.groqModel,
    temperature = 0,
)

HIGH_STAKES_KEYWORDS = [
    "delete", "remove all", "clear database", "wipe", "overwrite",
    "send email", "make payment", "transfer funds", "execute code",
]

def SupervisorAgent(state: AgentState) -> AgentState:
    
    console.print("\n[bold white on blue]  Supervisor Agent [/bold white on blue]")

    userQuery = state.get("userQuery", "")
    lowerQuery = userQuery.lower()

    matchedKeyword = next((kw for kw in HIGH_STAKES_KEYWORDS if kw in lowerQuery), None)

    if matchedKeyword:
        console.print(f"[bold red] High-stakes action detected: '{matchedKeyword}'[/bold red]")
        return {
            **state,
            "awaitingApproval": True,
            "approvalReason": f"Query contains sensitive keyword: '{matchedKeyword}'",
            "nextAgent": "human_approval",
        }

    console.print("[dim]Routing to retrieval pipeline...[/dim]")
    return {
        **state,
        "awaitingApproval": False,
        "approvalReason": "",
        "nextAgent": "parallel_node",
    }

def RouteAfterSupervisor(state: AgentState) -> str:
    
    if state.get("awaitingApproval"):
        return "human_approval"
    
    return "parallel_node"

def RouteAfterOutputSafety(state: AgentState) -> str:
    
    if not state.get("outputSafe", True):
        return "writer"
    
    return "end"