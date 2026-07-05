from state import AgentState
from rich.console import Console
import config

console = Console()

vectorStore = None

def SetVectorStore(vs):
    global vectorStore
    vectorStore = vs

def RetrieverAgent(state: AgentState) -> AgentState:
    
    console.print("\n[bold cyan] Retriever Agent[/bold cyan]")

    userQuery = state.get("userQuery", "")

    if vectorStore is None:
        console.print("[red]Vector store not initialized.[/red]")
        return {**state, "retrievedChunks": []}

    results = vectorStore.similarity_search_with_score(userQuery, k = config.retrieverTopK)

    chunks = []
    for doc, score in results:
        
        chunks.append({
            "content": doc.page_content,
            "source": doc.metadata.get("source", "unknown"),
            "score": round(float(score), 4),
        })
        
        console.print(f"[dim]  ↳ {doc.metadata.get('source', '?')} (score: {score:.3f})[/dim]")

    console.print(f"[cyan]Retrieved {len(chunks)} chunks.[/cyan]")
    return {**state, "retrievedChunks": chunks}