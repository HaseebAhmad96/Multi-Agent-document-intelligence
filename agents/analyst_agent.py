from langchain_groq import ChatGroq
from state import AgentState
from rich.console import Console
import config

console = Console()

llm = ChatGroq(
    api_key = config.groqApiKey,
    model = config.groqModel,
    temperature = config.groqTemperature,
)

def AnalystAgent(state: AgentState) -> AgentState:
    
    console.print("\n[bold magenta] Analyst Agent[/bold magenta]")

    userQuery = state.get("userQuery", "")
    chunks = state.get("retrievedChunks", [])
    memoryContext = state.get("memoryContext", "")

    if not chunks:
        return {**state, "analysisResult": "No relevant content was retrieved."}

    chunksText = "\n\n\n".join(
        [f"[Source: {c['source']}]\n{c['content']}" for c in chunks]
    )

    memorySection = f"\nUser context:\n{memoryContext}\n" if memoryContext else ""

    prompt = f"""You are a document analyst. Given the user question and retrieved passages, 
extract and structure the key information that directly answers the question.
Output as bullet points with source references.
{memorySection}
Question: {userQuery}

Retrieved Passages:
{chunksText}

Structured Analysis:"""

    response = llm.invoke(prompt)
    analysisResult = response.content.strip()
    console.print("[dim]Analysis complete.[/dim]")

    return {**state, "analysisResult": analysisResult}