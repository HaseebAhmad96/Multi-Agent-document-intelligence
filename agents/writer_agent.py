from langchain_groq import ChatGroq
from state import AgentState
from rich.console import Console
from rich.live import Live
from rich.text import Text
import config

console = Console()

llm = ChatGroq(
    api_key = config.groqApiKey,
    model = config.groqModel,
    temperature = config.groqTemperature,
    streaming = True,
)

def WriterAgent(state: AgentState) -> AgentState:
   
    console.print("\n[bold green]  Writer Agent[/bold green]")

    userQuery = state.get("userQuery", "")
    analysisResult = state.get("analysisResult", "")
    chunks = state.get("retrievedChunks", [])
    memoryContext = state.get("memoryContext", "")

    sources = list({c["source"] for c in chunks})

    memorySection = f"\nUser context:\n{memoryContext}\n" if memoryContext else ""

    prompt = f"""You are a precise technical writer. Using ONLY the structured analysis below,
compose a clear, complete, and grounded answer to the user's question.
Do not invent facts. Cite sources by name where relevant.
{memorySection}
Question: {userQuery}

Analysis:
{analysisResult}

Answer:"""

    console.print("[bold green]Answer:[/bold green]")
    fullAnswer = ""
    
    with Live(Text(""), refresh_per_second = 15, console = console) as live:
        for chunk in llm.stream(prompt):
            
            token = chunk.content
            fullAnswer += token
            live.update(Text(fullAnswer))

    console.print()

    return {
        **state,
        "finalAnswer": fullAnswer,
        "citedSources": sources,
    }